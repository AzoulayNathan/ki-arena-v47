from pathlib import Path
app = Path(r"C:\Users\User\Downloads\KI_ARENA_V44\KI_ARENA_V44\src\v40\app.js").read_text(encoding="utf-8")
print("markup", "cardMarkup21" in app)
print("hydrate", "hydrateCards21(root)" in app)
i = app.find("function card(")
print(app[i : i + 700])
print("---DRAFT BOTTOM---")
d = app.find('class="draft-bottom')
print(app[d : d + 250])
print("---MODES---")
j = app.find("start-mode")
print(app[j - 40 : j + 60])
print("---WORLDS---")
w = app.find('data-page="modes"')
print(app[w - 50 : w + 80])
print("---SETUP---")
s = app.find("function setup(")
chunk = app[s : s + 2500]
for key in ["primary", "start", "Jouer", "Lancer", "Commencer", "play-xl"]:
    print(key, key in chunk)
# find setup button
import re
print(re.findall(r"button\([^)]{0,80}\)", chunk)[:8])
