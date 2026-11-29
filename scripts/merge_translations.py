#!/usr/bin/env python3
"""Merge data/translations/NN_slug.en.json (aligned list of English strings) into
data/chunks/NN_slug.chunks.json. Refuses to run if lengths differ or any English is empty.
Re-running is safe: it just rewrites `en` from the translation files."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
for f in sorted((ROOT / "data" / "chunks").glob("*.chunks.json")):
    slug = f.name.replace(".chunks.json", "")
    t = ROOT / "data" / "translations" / f"{slug}.en.json"
    chunks = json.loads(f.read_text(encoding="utf-8"))
    en = json.loads(t.read_text(encoding="utf-8"))
    assert len(chunks) == len(en), f"{slug}: {len(chunks)} chunks vs {len(en)} translations"
    for i, (c, e) in enumerate(zip(chunks, en)):
        assert e.strip(), f"{slug}[{i}]: empty English"
        c["en"] = e.strip()
    f.write_text(json.dumps(chunks, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{slug}: {len(chunks)} merged")
