# -*- coding: utf-8 -*-
"""Extract V30 face-related CSS and strip body class prefixes so faces work in V44."""
from __future__ import annotations
import re
from pathlib import Path

V44 = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44")
SOURCES = [
    "src/v21/arcade.css",
    "src/v22/refonte.css",
    "src/v23/polish.css",
    "src/v24/polish.css",
    "src/v25/polish.css",
    "src/v27/polish.css",
    "src/v29/polish.css",
    "src/v30-ultimate/visual.css",
]

FACE_HINTS = re.compile(
    r"v21-face|v19-face|v24-rarity|v22-special|v21-card|v21-rarity|v21-equip|v21-reflection|v21-art|finish-black|finish-white|finish-gold|rarity-|layer-\d|special-mark",
    re.I,
)

BODY_PREFIX = re.compile(
    r"body(?:\.(?:v\d+[\w-]*|arena-v\d+|v44-app|v30-faces))+(\s+|,)",
)

out_parts = ["/* AUTO: V30 face bundle for V44 — face/rarity/finish only */\n"]
kept_rules = 0
skipped = 0

# Very simple CSS rule splitter (not a full parser; good enough for these files)
rule_re = re.compile(r"([^{}@][^{]*)\{([^{}]*)\}", re.S)
at_re = re.compile(r"@(keyframes|font-face|media|supports)[^{]*\{", re.I)

for rel in SOURCES:
    path = V44 / rel
    if not path.exists():
        continue
    text = path.read_text(encoding="utf-8", errors="replace")
    out_parts.append(f"\n/* ---- from {rel} ---- */\n")
    # drop comments
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    pos = 0
    while pos < len(text):
        # skip @keyframes blocks roughly
        m_at = re.match(r"@(keyframes)[^{]+\{", text[pos:], re.I)
        if m_at:
            # find matching close
            i = pos + m_at.end()
            depth = 1
            while i < len(text) and depth:
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                i += 1
            block = text[pos:i]
            if FACE_HINTS.search(block):
                # strip body prefixes inside
                block2 = BODY_PREFIX.sub(r"\1", block)
                block2 = re.sub(r"body\.(?:v\d+[\w-]*|arena-v\d+)+\s+", "", block2)
                out_parts.append(block2)
                kept_rules += 1
            else:
                skipped += 1
            pos = i
            continue
        m = rule_re.match(text, pos)
        if not m:
            pos += 1
            continue
        sel, body = m.group(1).strip(), m.group(2)
        pos = m.end()
        if not FACE_HINTS.search(sel) and not FACE_HINTS.search(body):
            skipped += 1
            continue
        # strip body class stacks from selectors
        sel2 = BODY_PREFIX.sub(r"\1", sel)
        sel2 = re.sub(r"body(?:\.(?:v\d+[\w-]*|arena-v\d+|v44-app|v30-faces))+", "", sel2)
        sel2 = re.sub(r"\s{2,}", " ", sel2).strip(" ,")
        if not sel2:
            skipped += 1
            continue
        out_parts.append(f"{sel2}{{{body}}}\n")
        kept_rules += 1

bundle = V44 / "src/v44/v30-face-bundle.css"
bundle.write_text("".join(out_parts), encoding="utf-8")
print("wrote", bundle, "kept", kept_rules, "skipped", skipped, "bytes", bundle.stat().st_size)

# Slim index.html CSS links
index = V44 / "index.html"
html = index.read_text(encoding="utf-8")
link_block = (
    '<link rel="stylesheet" href="src/v40/game.css">'
    '<link rel="stylesheet" href="src/v44/v30-face-bundle.css">'
    '<link rel="stylesheet" href="src/v44/cards.css">'
)
html2 = re.sub(r'<link rel="stylesheet" href="[^"]+\.css">', "", html)
html2 = html2.replace("</title>", "</title>" + link_block, 1)
# body: keep light marker only
html2 = re.sub(
    r"<body[^>]*>",
    '<body class="v44-app v30-faces">',
    html2,
    count=1,
)
index.write_text(html2, encoding="utf-8")
print("index slimmed")
print(index.read_text(encoding="utf-8")[:500])
