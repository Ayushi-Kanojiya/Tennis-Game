import json
import pandas as pd

# --- 1. Competitions + Categories ---
with open("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/json_files/competitions.json", encoding="utf-8") as f:
    data = json.load(f)

categories, competitions = [], []

for c in data.get("competitions", []):
    categories.append({
        "category_id": c["category"]["id"],
        "category_name": c["category"]["name"]
    })
    competitions.append({
        "competition_id": c["id"],
        "competition_name": c["name"],
        "parent_id": c.get("parent_id"),
        "type": c.get("type"),
        "gender": c.get("gender"),
        "category_id": c["category"]["id"]
    })

pd.DataFrame(categories).drop_duplicates().to_csv("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/csv_files/categories.csv", index=False)
pd.DataFrame(competitions).drop_duplicates().to_csv("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/csv_files/competitions.csv", index=False)


# --- 2. Complexes + Venues ---
with open("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/json_files/complexes.json", encoding="utf-8") as f:
    data = json.load(f)

complexes, venues = [], []

for cx in data.get("complexes", []):
    complexes.append({
        "complex_id": cx["id"],
        "complex_name": cx["name"]
    })
    for v in cx.get("venues", []):
        venues.append({
            "venue_id": v["id"],
            "venue_name": v["name"],
            "city_name": v.get("city_name"),
            "country_name": v.get("country_name"),
            "country_code": v.get("country_code"),
            "timezone": v.get("timezone"),
            "complex_id": cx["id"]
        })

pd.DataFrame(complexes).drop_duplicates().to_csv("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/csv_files/complexes.csv", index=False)
pd.DataFrame(venues).drop_duplicates().to_csv("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/csv_files/venues.csv", index=False)


# --- 3. Competitors + Rankings ---
with open("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/json_files/doubles_rankings.json", encoding="utf-8") as f:
    data = json.load(f)

competitors, rankings = [], []

for league in data.get("rankings", []):
    for r in league.get("competitor_rankings", []):
        comp = r["competitor"]
        competitors.append({
            "competitor_id": comp["id"],
            "name": comp["name"],
            "country": comp.get("country"),
            "country_code": comp.get("country_code"),
            "abbreviation": comp.get("abbreviation")
        })
        rankings.append({
            "rank_position": r["rank"],
            "movement": r.get("movement"),
            "points": r.get("points"),
            "competitions_played": r.get("competitions_played"),
            "competitor_id": comp["id"],
            "league_name": league.get("name"),
            "league_gender": league.get("gender"),
            "ranking_year": league.get("year"),
            "ranking_week": league.get("week")
        })

pd.DataFrame(competitors).drop_duplicates().to_csv("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/csv_files/competitors.csv", index=False)
pd.DataFrame(rankings).to_csv("D:/Labmentrix/Tennis_Game_Analytics/Data Extraction/csv_files/competitor_rankings.csv", index=False)

print("Conversion complete! 6 CSV files created:")
print("categories.csv, competitions.csv, complexes.csv, venues.csv, competitors.csv, competitor_rankings.csv")
