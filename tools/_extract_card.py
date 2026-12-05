from pathlib import Path
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
i = app.find("function card(h,")
# Find next top-level function after card (same indent: newline + "function ")
next_fns = []
pos = i + 1
while True:
    n = app.find("\nfunction ", pos)
    if n < 0:
        break
    next_fns.append((n + 1, app[n + 1 : n + 40]))
    if len(next_fns) >= 5:
        break
    pos = n + 1
print("next functions:", next_fns)
# card ends at first next function
end = next_fns[0][0] if next_fns else i + 5000
chunk = app[i:end].rstrip()
# strip trailing incomplete? should end with }
out = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44\_card_full.js")
out.write_text(chunk, encoding="utf-8")
print("len", len(chunk))
# write head/tail ascii-safe
Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44\_card_head.txt").write_text(chunk[:3000], encoding="utf-8")
Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\data\REPORTS_V44\_card_tail.txt").write_text(chunk[-1500:], encoding="utf-8")
print("wrote head/tail")
