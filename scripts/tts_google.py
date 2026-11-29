#!/usr/bin/env python3
"""Synthesize podcast-ready bilingual (JP->EN) chapter audio via Google Cloud
Text-to-Speech, authenticated with a service-account JSON key. Output is
licensed for public redistribution per Google Cloud's terms (unlike macOS
system voices — see README "音声ファイルの公開範囲について").

Usage:
  python3 scripts/tts_google.py --chapter 02_tales_001_011 --creds ~/path/to/key.json
  python3 scripts/tts_google.py --all --creds ~/path/to/key.json

  # or set GOOGLE_APPLICATION_CREDENTIALS once and omit --creds:
  export GOOGLE_APPLICATION_CREDENTIALS=~/path/to/key.json

The service-account key file never gets read into this script's own logs or
printed anywhere — only handed to google-auth, which uses it to mint a
short-lived bearer token per request.

Requires: pip install -r scripts/requirements.txt; ffmpeg.

Copied verbatim (structure-wise) from
~/Documents/representative-men-of-japan-reader/scripts/tts_google.py.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

import requests
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2 import service_account

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHUNKS_DIR = os.path.join(REPO, "data", "chunks")
OUT_DIR = os.path.join(REPO, "audio_podcast")

JP_VOICE = {"languageCode": "ja-JP", "name": "ja-JP-Neural2-B"}  # female
EN_VOICE = {"languageCode": "en-US", "name": "en-US-Neural2-F"}  # female
GAP_WITHIN = 0.35
GAP_BETWEEN = 0.9
API_URL = "https://texttospeech.googleapis.com/v1/text:synthesize"
SCOPES = ["https://www.googleapis.com/auth/cloud-platform"]


def get_credentials(key_path):
    creds = service_account.Credentials.from_service_account_file(key_path, scopes=SCOPES)
    creds.refresh(GoogleAuthRequest())
    return creds


def synth(text, voice, creds, session, retries=3, ssml=False):
    payload = {
        "input": {"ssml": text} if ssml else {"text": text},
        "voice": voice,
        "audioConfig": {"audioEncoding": "MP3"},
    }
    for attempt in range(retries):
        if not creds.valid:
            creds.refresh(GoogleAuthRequest())
        resp = session.post(
            API_URL,
            json=payload,
            headers={"Authorization": f"Bearer {creds.token}"},
            timeout=30,
        )
        if resp.status_code == 200:
            import base64
            return base64.b64decode(resp.json()["audioContent"])
        if resp.status_code in (429, 500, 503) and attempt < retries - 1:
            continue
        raise RuntimeError(f"TTS request failed ({resp.status_code}): {resp.text}")
    raise RuntimeError("unreachable")


RUBY = re.compile(r"｜(.*?)《(.*?)》")
KANJI = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


def xml_esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def load_reading_dict():
    """Readings that Aozora gives once (first occurrence) reused for later, un-annotated occurrences.
    Only multi-character bases with kanji, and only when every annotation of that base agrees."""
    seen = {}
    for f in glob.glob(os.path.join(CHUNKS_DIR, "*.chunks.json")):
        for c in json.load(open(f, encoding="utf-8")):
            for base, yomi in RUBY.findall(c.get("jp_ruby", "")):
                if len(base) >= 2 and KANJI.search(base):
                    seen.setdefault(base, set()).add(yomi)
    return {b: next(iter(y)) for b, y in seen.items() if len(y) == 1}


def jp_speech(c, readings):
    """(text, is_ssml) for the Japanese half of a chunk."""
    if c.get("tts_jp"):
        return c["tts_jp"], False
    src = c.get("jp_ruby") or c.get("jp", "")
    if c.get("kind") == "note":
        src = src.lstrip("○")
    if c.get("kind") == "song":
        src = re.sub(r"^一\s*", "", src)
        src = src.replace("〻", "")  # repeat mark at verse ends: a singing cue, not a word
    src = re.sub(r"(.)〻", r"\1\1", src)  # elsewhere 〻 repeats the previous character (めず〻ぐり → めずずぐり)
    # split into annotated / plain runs; plain runs get the dictionary readings (longest first)
    out, pos = [], 0
    keys = sorted(readings, key=len, reverse=True)
    pat = re.compile("|".join(map(re.escape, keys))) if keys else None
    def plain_run(t):
        if not pat:
            return xml_esc(t)
        res, p = [], 0
        for m in pat.finditer(t):
            res.append(xml_esc(t[p:m.start()]))
            res.append(f'<sub alias="{xml_esc(readings[m.group(0)])}">{xml_esc(m.group(0))}</sub>')
            p = m.end()
        res.append(xml_esc(t[p:]))
        return "".join(res)
    for m in RUBY.finditer(src):
        out.append(plain_run(src[pos:m.start()]))
        out.append(f'<sub alias="{xml_esc(m.group(2))}">{xml_esc(m.group(1))}</sub>')
        pos = m.end()
    out.append(plain_run(src[pos:]))
    return "<speak>" + "".join(out) + "</speak>", True


def make_silence(duration, out_path):
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
         "-i", "anullsrc=r=44100:cl=mono", "-t", str(duration), out_path],
        check=True,
    )


def build_chapter(slug, creds):
    chunks_path = os.path.join(CHUNKS_DIR, f"{slug}.chunks.json")
    chunks = json.load(open(chunks_path, encoding="utf-8"))
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, f"{slug}.mp3")
    session = requests.Session()

    with tempfile.TemporaryDirectory() as tmp:
        gap_within = os.path.join(tmp, "gap_within.aiff")
        gap_between = os.path.join(tmp, "gap_between.aiff")
        make_silence(GAP_WITHIN, gap_within)
        make_silence(GAP_BETWEEN, gap_between)

        segments = []
        readings = load_reading_dict()
        for i, pair in enumerate(chunks):
            en_text = (pair.get("tts_en") or pair.get("en", "")).strip()
            if pair.get("jp", "").strip():
                jp_text, is_ssml = jp_speech(pair, readings)
                jp_mp3 = os.path.join(tmp, f"{i:04d}_jp.mp3")
                open(jp_mp3, "wb").write(synth(jp_text, JP_VOICE, creds, session, ssml=is_ssml))
                segments += [jp_mp3, gap_within]
            if en_text:
                en_mp3 = os.path.join(tmp, f"{i:04d}_en.mp3")
                open(en_mp3, "wb").write(synth(en_text, EN_VOICE, creds, session))
                segments += [en_mp3, gap_between]
            print(f"  [{slug}] {i + 1}/{len(chunks)} synthesized", flush=True)

        concat_list = os.path.join(tmp, "concat.txt")
        with open(concat_list, "w") as f:
            for p in segments:
                f.write(f"file '{p}'\n")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
             "-i", concat_list, "-c:a", "libmp3lame", "-b:a", "128k", out_path],
            check=True,
        )
    print(f"Wrote {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter", help="single chapter slug, e.g. 01_ethical_system")
    ap.add_argument("--all", action="store_true", help="build all completed chapters")
    ap.add_argument("--dry-run", action="store_true", help="print the SSML/text that would be sent, no API calls")
    ap.add_argument("--creds", help="path to service-account JSON key "
                     "(else reads GOOGLE_APPLICATION_CREDENTIALS env var)")
    args = ap.parse_args()

    if args.dry_run:
        readings = load_reading_dict()
        slug = args.chapter or "02_tales_001_011"
        for c in json.load(open(os.path.join(CHUNKS_DIR, f"{slug}.chunks.json"), encoding="utf-8")):
            print(jp_speech(c, readings)[0] if c.get("jp") else "", "||", c.get("tts_en") or c.get("en"))
        return

    key_path = args.creds or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not key_path or not os.path.isfile(os.path.expanduser(key_path)):
        sys.exit("No usable service-account key file. Pass --creds <path> or set "
                 "GOOGLE_APPLICATION_CREDENTIALS.")
    key_path = os.path.expanduser(key_path)
    creds = get_credentials(key_path)

    if args.all:
        # Deliberately NOT a glob over data/chunks/*.chunks.json: that directory also
        # holds English-only staging files for chapters not yet translated (and two
        # stray duplicate files) — see scripts/make_manifest.py and README "翻訳の進捗".
        # Only synthesize chapters that are actually done.
        COMPLETED_SLUGS = [
            "01_preface", "02_tales_001_011", "03_tales_012_023", "04_tales_024_039",
            "05_tales_040_055", "06_tales_056_068", "07_tales_069_080", "08_tales_081_092",
            "09_tales_093_101", "10_tales_102_114", "11_tales_115_119",
        ]
        slugs = COMPLETED_SLUGS
    elif args.chapter:
        slugs = [args.chapter]
    else:
        sys.exit("Pass --chapter <slug> or --all")

    for slug in slugs:
        build_chapter(slug, creds)


if __name__ == "__main__":
    main()
