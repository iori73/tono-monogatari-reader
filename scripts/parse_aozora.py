#!/usr/bin/env python3
"""Parse the Aozora Bunko XHTML of 遠野物語 (card 52504, 新字新仮名) into a structure that keeps ruby.

Input : data/raw/aozora-52504.utf8.html   (the Shift_JIS original converted to UTF-8)
Output: data/raw/tono-structure.json
  {
    "dedication": "<ruby text>",
    "preface":    ["<para>", ...],
    "epigraph":   {"poem": "...", "signed": "柳田国男"},
    "stories":    [{"num": 1, "kanji": "一", "paras": [{"kind": "body"|"note"|"subhead"|"song", "text": "..."}]}]
  }
Ruby is kept inline as ｜本字《よみ》 (the Aozora text convention). Gaiji images are replaced by the
Unicode character decoded from their JIS X 0213 men-ku-ten code (euc_jis_2004), never guessed.
The 題目 (topic index) and the four illustrations are not carried over (see README).
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw" / "aozora-52504.utf8.html"
OUT = ROOT / "data" / "raw" / "tono-structure.json"

KANJI_NUM = {"〇": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def kanji_to_int(s):
    # Aozora numbers the stories positionally: 一〇 = 10, 一一九 = 119
    if s == "九十":  # Aozora writes story 90 as 九十, every other number positionally
        return 90
    n = 0
    for ch in s:
        n = n * 10 + KANJI_NUM[ch]
    return n


def gaiji(m):
    alt = m.group(1)
    code = re.search(r"(\d)-(\d+)-(\d+)", alt)
    assert code, alt
    _, ku, ten = map(int, code.groups())
    return bytes([0xA0 + ku, 0xA0 + ten]).decode("euc_jis_2004")


def inline(s):
    s = re.sub(r'<img[^>]*class="gaiji"[^>]*>', lambda m: gaiji(re.search(r'alt="([^"]*)"', m.group(0))), s)
    s = re.sub(r'<img[^>]*alt="([^"]*)"[^>]*>', "", s)  # illustrations: dropped
    s = re.sub(r"<ruby><rb>(.*?)</rb><rp>（</rp><rt>(.*?)</rt><rp>）</rp></ruby>", r"｜\1《\2》", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip().lstrip("　").strip()


def main():
    raw = SRC.read_text(encoding="utf-8").replace("\r", "")
    body = raw.split('<div class="main_text">', 1)[1].split('<div class="bibliographical_information">', 1)[0]
    lines = [l for l in body.split("\n")]

    out = {"dedication": None, "preface": [], "epigraph": {}, "stories": []}
    state = "start"
    cur = None
    in_note = False
    for l in lines:
        if not l.strip() or l.strip() in ("<br />", "</div>"):
            if l.strip() == "</div>":
                in_note = False
            continue
        if 'class="notes"' in l and "［＃" in l:
            continue
        if state == "start" and 'class="jisage_5"' in l:
            out["dedication"] = inline(l); state = "preface"; continue
        if state == "preface":
            if 'class="jisage_3"' in l:
                out["epigraph"]["poem"] = inline(l); continue
            if 'class="chitsuki_3"' in l:
                out["epigraph"]["signed"] = inline(l); state = "index"; continue
            out["preface"].append(inline(l)); continue
        if state == "index":
            if "dogyo-o-midashi" not in l:
                continue
            state = "stories"
        m = re.match(r'<h3 class="dogyo-o-midashi"><a [^>]*>([〇一二三四五六七八九十]+)</a></h3>(.*)', l)
        if m:
            cur = {"num": kanji_to_int(m.group(1)), "kanji": m.group(1), "paras": []}
            out["stories"].append(cur)
            in_note = False
            t = inline(m.group(2))
            if t:
                cur["paras"].append({"kind": "body", "text": t})
            continue
        if cur is None:
            continue
        if 'class="sho1"' in l and l.strip().startswith("<div"):
            in_note = True
            t = inline(l)
            if t:
                cur["paras"].append({"kind": "note", "text": t})
            continue
        if 'class="burasage"' in l:
            # end of a note block (empty hanging-indent div), or a hanging-indented note line
            t = inline(l)
            if t:
                cur["paras"].append({"kind": "note", "text": t})
            if l.rstrip().endswith("</div></div>"):
                in_note = False
            continue
        if 'class="naka-midashi"' in l:
            cur["paras"].append({"kind": "subhead", "text": inline(l)}); continue
        if 'class="illustration"' in l:
            continue
        t = inline(l)
        if not t:
            continue
        if cur["num"] == 119 and t == "○":
            continue  # a bare ○ between song verses in the source; no text of its own
        if cur["num"] == 119 and t.startswith("一　"):
            cur["paras"].append({"kind": "song", "text": t}); continue
        if in_note or t.startswith("○"):
            cur["paras"].append({"kind": "note", "text": t}); continue
        if cur["num"] == 119 and t.startswith("一　"):
            cur["paras"].append({"kind": "song", "text": t}); continue
        cur["paras"].append({"kind": "body", "text": t})

    # Story 119's verses sit inside the note markup in the source; classify them by their own shape.
    s119 = out["stories"][-1]
    s119["paras"] = [p for p in s119["paras"] if p["text"] != "○"]
    for p in s119["paras"]:
        if p["text"].startswith("一　"):
            p["kind"] = "song"

    nums = [s["num"] for s in out["stories"]]
    assert nums == list(range(1, 120)), nums
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    plain = lambda t: re.sub(r"｜(.*?)《.*?》", r"\1", t)
    total = sum(len(plain(p["text"])) for s in out["stories"] for p in s["paras"])
    kinds = {}
    for s in out["stories"]:
        for p in s["paras"]:
            kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    print(f"stories {len(nums)}, chars {total}, preface paras {len(out['preface'])}, kinds {kinds}")


if __name__ == "__main__":
    main()
