import mysql.connector
import pandas as pd
import os
from dotenv import load_dotenv

# 1. Load environment variables from .env file
load_dotenv()

# 2. Connect to MySQL (autocommit enabled)
connection = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=os.getenv("MYSQL_PORT"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DB"),
    autocommit=True
)
cursor = connection.cursor()

# 3. Debugging: Confirm database and tables
cursor.execute("SELECT DATABASE();")
print("Connected to DB:", cursor.fetchone()[0])

cursor.execute("SHOW TABLES;")
tables = [t[0] for t in cursor.fetchall()]
print("Available Tables:", tables)

# 4. Check row counts for cleaned_* tables
for table in [
    "cleaned_competitions", "cleaned_categories", "cleaned_venues",
    "cleaned_complexes", "cleaned_competitors", "cleaned_competitor_rankings"
]:
    if table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        print(f"{table} rows:", cursor.fetchone()[0])
    else:
        print(f"{table} not found in DB")

# 5. Define all queries (your original queries with cleaned_* tables)
queries = {
    # Competitions
    "Competitions with Category": """
        SELECT c.competition_id, c.competition_name, cat.category_name
        FROM cleaned_competitions c
        JOIN cleaned_categories cat
        ON c.category_id = cat.category_id;
    """,
    "Competition Count per Category": """
        SELECT cat.category_name, COUNT(c.competition_id) AS competition_count
        FROM cleaned_competitions c
        JOIN cleaned_categories cat
        ON c.category_id = cat.category_id
        GROUP BY cat.category_name;
    """,
    "Doubles Competitions": """
        SELECT competition_id, competition_name
        FROM cleaned_competitions
        WHERE type = 'doubles';
    """,
    "Competitions by Category (ITF Men Example)": """
        SELECT competition_id, competition_name
        FROM cleaned_competitions
        WHERE category_id = (SELECT category_id FROM cleaned_categories WHERE category_name = 'ITF Men');
    """,
    "Parent vs Sub Competitions": """
        SELECT parent.competition_name AS parent_name, child.competition_name AS sub_competition
        FROM cleaned_competitions parent
        JOIN cleaned_competitions child
        ON parent.competition_id = child.parent_id
        WHERE child.parent_id IS NOT NULL;
    """,
    "Competition Types Distribution": """
        SELECT cat.category_name, c.type, COUNT(c.competition_id) AS competition_count
        FROM cleaned_competitions c
        JOIN cleaned_categories cat
        ON c.category_id = cat.category_id
        GROUP BY cat.category_name, c.type;
    """,
    "Top-Level Competitions": """
        SELECT competition_id, competition_name
        FROM cleaned_competitions
        WHERE parent_id IS NULL OR parent_id = '';
    """,

    # Venues & Complexes
    "Venues with Complex": """
        SELECT v.venue_id, v.venue_name, c.complex_name
        FROM cleaned_venues v
        JOIN cleaned_complexes c
        ON v.complex_id = c.complex_id;
    """,
    "Venue Count per Complex": """
        SELECT c.complex_name, COUNT(v.venue_id) AS venue_count
        FROM cleaned_venues v
        JOIN cleaned_complexes c
        ON v.complex_id = c.complex_id
        GROUP BY c.complex_name;
    """,
    "Venues in Chile": """
        SELECT venue_id, venue_name, city_name, country_name, timezone
        FROM cleaned_venues
        WHERE country_name = 'Chile';
    """,
    "Venues and Timezones": """
        SELECT venue_id, venue_name, timezone
        FROM cleaned_venues;
    """,
    "Complexes with >1 Venue": """
        SELECT c.complex_name, COUNT(v.venue_id) AS venue_count
        FROM cleaned_venues v
        JOIN cleaned_complexes c
        ON v.complex_id = c.complex_id
        GROUP BY c.complex_name
        HAVING COUNT(v.venue_id) > 1;
    """,
    "Venues per Country": """
        SELECT country_name, COUNT(venue_id) AS venue_count
        FROM cleaned_venues
        GROUP BY country_name;
    """,
    "Venues in Nacional Complex": """
        SELECT v.venue_id, v.venue_name
        FROM cleaned_venues v
        JOIN cleaned_complexes c
        ON v.complex_id = c.complex_id
        WHERE c.complex_name = 'Nacional';
    """,

    # Competitors & Rankings
    "Competitors with Rank and Points": """
        SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr
        ON comp.competitor_id = cr.competitor_id;
    """,
    "Top 5 Competitors": """
        SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr
        ON comp.competitor_id = cr.competitor_id
        WHERE cr.rank_position BETWEEN 1 AND 5;
    """,
    "Stable Rank Competitors": """
        SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.movement, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr
        ON comp.competitor_id = cr.competitor_id
        WHERE cr.movement = 0;
    """,
    "Total Points by Country (Croatia Example)": """
        SELECT comp.country, SUM(cr.points) AS total_points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr
        ON comp.competitor_id = cr.competitor_id
        WHERE comp.country = 'Croatia'
        GROUP BY comp.country;
    """,
    "Competitors per Country": """
        SELECT comp.country, COUNT(comp.competitor_id) AS competitor_count
        FROM cleaned_competitors comp
        GROUP BY comp.country;
    """,
    "Competitors with Highest Points": """
        SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr
        ON comp.competitor_id = cr.competitor_id
        WHERE cr.points = (
          SELECT MAX(points)
          FROM cleaned_competitor_rankings
        );
    """
}

# 6. Execute queries and store results
results = {}
for title, query in queries.items():
    print(f"\nRunning: {title}")
    cursor.execute(query)
    rows = cursor.fetchall()
    col_names = [desc[0] for desc in cursor.description]
    df = pd.DataFrame(rows, columns=col_names)
    results[title] = df
    print(df.head())  # Show preview

# 7. Close connection
cursor.close()
connection.close()
print("\nAll queries executed successfully")

