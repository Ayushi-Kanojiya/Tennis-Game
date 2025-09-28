import json

# === Competitions + Categories ===
with open("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/json_files/competitions.json", encoding="utf-8") as f:
    data = json.load(f)

competitions = data.get("competitions", [])
print("Total Competitions:", len(competitions))

categories = set()
for comp in competitions:
    cat = comp.get("category", {})
    if "id" in cat:
        categories.add((cat["id"], cat.get("name", "")))
print("Total Categories:", len(categories))

# === Complexes + Venues ===
with open("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/json_files/complexes.json", encoding="utf-8") as f:
    data = json.load(f)

complexes = data.get("complexes", [])
print("Total Complexes:", len(complexes))

venue_count = sum(len(c.get("venues", [])) for c in complexes)
print("Total Venues:", venue_count)

# === Competitors + Competitor_Rankings ===
with open("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/json_files/doubles_rankings.json", encoding="utf-8") as f:
    data = json.load(f)

rankings_total = 0
competitors = set()

for league in data.get("rankings", []):
    rankings_total += len(league.get("competitor_rankings", []))
    for r in league.get("competitor_rankings", []):
        comp = r.get("competitor", {})
        if "id" in comp:
            competitors.add((comp["id"], comp.get("name", "")))

print("Total Competitor Rankings:", rankings_total)
print("Total Competitors:", len(competitors))
