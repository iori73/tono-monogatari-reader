import json, os

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "chunks")

# Explicit whitelist (not a glob) so stray files in data/chunks/ are never picked up by the build.
COMPLETED_SLUGS = [
    "01_preface",
    "02_tales_001_011",
    "03_tales_012_023",
    "04_tales_024_039",
    "05_tales_040_055",
    "06_tales_056_068",
    "07_tales_069_080",
    "08_tales_081_092",
    "09_tales_093_101",
    "10_tales_102_114",
    "11_tales_115_119",
]

ICON_CYCLE = ["11-ripple.svg", "10-sprout.svg", "06-fan.svg", "12-petal.svg", "17-horizon.svg"]
icons = {slug: ICON_CYCLE[i % len(ICON_CYCLE)] for i, slug in enumerate(COMPLETED_SLUGS)}

chapters = []
for i, slug in enumerate(COMPLETED_SLUGS, start=1):
    f = os.path.join(OUT_DIR, f"{slug}.chunks.json")
    chunks = json.load(open(f, encoding="utf-8"))
    title = chunks[0]
    assert title["jp"], f"{slug}: first chunk (chapter title) has empty jp — not ready for the manifest"
    word_count = sum(len(c.get("en", "").split()) for c in chunks)
    reading_minutes = max(1, round(word_count / 200))
    chapters.append({
        "num": i,
        "slug": slug,
        "jp_title": title["jp"],
        "en_title": title["en"],
        "icon": icons[slug],
        "chunk_count": len(chunks),
        "reading_minutes": reading_minutes,
    })

manifest_path = os.path.join(OUT_DIR, "chapters.json")
json.dump(chapters, open(manifest_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for c in chapters:
    print(c["num"], c["slug"], c["jp_title"], "|", c["en_title"], "~", c["reading_minutes"], "min")
