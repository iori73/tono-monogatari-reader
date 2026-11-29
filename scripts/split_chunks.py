#!/usr/bin/env python3
"""Split data/raw/tono-structure.json into per-episode, sentence-level chunk JSON.

Output: data/chunks/NN_slug.chunks.json   [{jp, en, para_break, kind, jp_ruby?, tts_jp?, tts_en?}]
  - jp       : plain Japanese (ruby bases only), what the page shows when ruby is off and what search uses
  - jp_ruby  : the same text with ruby kept as ｜本字《よみ》 (only when the chunk has ruby)
  - kind     : title | story_no | body | note | subhead | song | dedication | epigraph
  - tts_jp / tts_en : what the audio says when it should differ from the text (story numbers)
  The first chunk of each file is the episode title (para_break true), as in the other readers.
  `en` is left empty here; the English lives in data/translations/ and is merged later.
Usage : python3 scripts/split_chunks.py          (refuses to overwrite files that already have English)
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw" / "tono-structure.json"
OUT = ROOT / "data" / "chunks"

# (slug, first story, last story, jp title, en title). Episode 1 is the dedication + preface.
EPISODES = [
    ("01_preface", None, None, "序", "Preface"),
    ("02_tales_001_011", 1, 11, "一〜一一", "Tales 1 to 11"),
    ("03_tales_012_023", 12, 23, "一二〜二三", "Tales 12 to 23"),
    ("04_tales_024_039", 24, 39, "二四〜三九", "Tales 24 to 39"),
    ("05_tales_040_055", 40, 55, "四〇〜五五", "Tales 40 to 55"),
    ("06_tales_056_068", 56, 68, "五六〜六八", "Tales 56 to 68"),
    ("07_tales_069_080", 69, 80, "六九〜八〇", "Tales 69 to 80"),
    ("08_tales_081_092", 81, 92, "八一〜九二", "Tales 81 to 92"),
    ("09_tales_093_101", 93, 101, "九三〜一〇一", "Tales 93 to 101"),
    ("10_tales_102_114", 102, 114, "一〇二〜一一四", "Tales 102 to 114"),
    ("11_tales_115_119", 115, 119, "一一五〜一一九", "Tales 115 to 119"),
]

# Episode titles chosen after translation (descriptive); the ranges above are the fallback.
_t = ROOT / "data" / "episode-titles.json"
TITLES = {k: tuple(v) for k, v in json.loads(_t.read_text(encoding="utf-8")).items()} if _t.exists() else {}

RUBY = re.compile(r"｜(.*?)《(.*?)》")
plain = lambda t: RUBY.sub(r"\1", t)


def sentences(par):
    # split after 。 (and any closing quote/bracket that follows it); keep 。 inside the sentence
    out, cur, i = [], "", 0
    while i < len(par):
        cur += par[i]
        if par[i] == "。":
            j = i + 1
            while j < len(par) and par[j] in "」』）)":
                cur += par[j]; j += 1
            # never split inside ruby markup
            if cur.count("｜") == cur.count("》"):
                out.append(cur.strip()); cur = ""
            i = j; continue
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out


def chunk(text, kind, para_break, **extra):
    c = {"jp": plain(text), "en": "", "para_break": para_break, "kind": kind}
    if "｜" in text:
        c["jp_ruby"] = text
    c.update(extra)
    return c


def main():
    d = json.loads(SRC.read_text(encoding="utf-8"))
    stories = {s["num"]: s for s in d["stories"]}
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, a, b, jp_title, en_title in EPISODES:
        f = OUT / f"{slug}.chunks.json"
        if f.exists() and any(c.get("en") for c in json.loads(f.read_text(encoding="utf-8"))[1:]):
            print(f"skip {f.name}: already has English"); continue
        jp_title, en_title = TITLES.get(slug, (jp_title, en_title))
        title = {"jp": jp_title, "en": en_title, "para_break": True, "kind": "title"}
        if a is not None:
            title["tts_jp"] = f"{jp_title}。第{a}話から第{b}話。"
            title["tts_en"] = f"{en_title}. Tales {a} to {b}."
        chunks = [title]
        if a is None:
            chunks.append(chunk(d["dedication"], "dedication", True))
            for par in d["preface"]:
                for k, s in enumerate(sentences(par)):
                    chunks.append(chunk(s, "body", k == 0))
            chunks.append(chunk(d["epigraph"]["poem"], "epigraph", True))
        else:
            for n in range(a, b + 1):
                s = stories[n]
                chunks.append({"jp": s["kanji"], "en": str(n), "para_break": True, "kind": "story_no",
                               "tts_jp": f"その{s['kanji']}" if n != 90 else "その九十",
                               "tts_en": f"Tale {n}."})
                for p in s["paras"]:
                    if p["kind"] in ("subhead", "song"):
                        chunks.append(chunk(p["text"], p["kind"], True))
                        continue
                    for k, sen in enumerate(sentences(p["text"])):
                        # a story's first sentence continues the number line, as in the book
                        chunks.append(chunk(sen, p["kind"], k == 0))
        f.write_text(json.dumps(chunks, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{f.name}: {len(chunks)} chunks, longest jp {max(len(c['jp']) for c in chunks)}")


if __name__ == "__main__":
    main()
