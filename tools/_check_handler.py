# -*- coding: utf-8 -*-
from pathlib import Path
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
needle = "if(a==='preview-fx')"
i = app.find(needle)
print("idx", i)
print(repr(app[i : i + 700]))
# syntax sanity: unmatched braces in that region
chunk = app[i : i + 700]
print("braces", chunk.count("{"), chunk.count("}"))
# ensure el.dataset
print("uses el.dataset.fx", "el.dataset.fx" in chunk)
print("uses t.dataset.fx", "t.dataset.fx" in chunk)
