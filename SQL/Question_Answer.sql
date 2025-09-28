-- List all competitions along with their category name
SELECT c.competition_id, c.competition_name, cat.category_name
FROM cleaned_competitions c
JOIN cleaned_categories cat
ON c.category_id = cat.category_id;

-- Count the number of competitions in each category  
SELECT cat.category_name, COUNT(c.competition_id) AS competition_count
FROM cleaned_competitions c
JOIN cleaned_categories cat
ON c.category_id = cat.category_id
GROUP BY cat.category_name;

-- Find all competitions of type doubles
SELECT competition_id, competition_name
FROM cleaned_competitions
WHERE type = 'doubles';
 
-- Get competitions that belong to a specific category (e.g., 'ITF Men')
SELECT competition_id, competition_name
FROM cleaned_competitions
WHERE category_id = (SELECT category_id FROM cleaned_categories WHERE category_name = 'ITF Men');

-- Identify parent competitions and their sub-competitions
SELECT parent.competition_name AS parent_name, child.competition_name AS sub_competition
FROM cleaned_competitions parent
JOIN cleaned_competitions child
ON parent.competition_id = child.parent_id
WHERE child.parent_id IS NOT NULL;

-- Analyze the distribution of competition types by category
SELECT cat.category_name, c.type, COUNT(c.competition_id) AS competition_count
FROM cleaned_competitions c
JOIN cleaned_categories cat
ON c.category_id = cat.category_id
GROUP BY cat.category_name, c.type;

-- List all competitions with no parent (Top-level competitions)
SELECT competition_id, competition_name
FROM cleaned_competitions
WHERE parent_id IS NULL OR parent_id = '';

-- List all venues along with their associated complex name
SELECT v.venue_id, v.venue_name, c.complex_name
FROM cleaned_venues v
JOIN cleaned_complexes c
ON v.complex_id = c.complex_id;

-- Count the number of venues in each complex
SELECT c.complex_name, COUNT(v.venue_id) AS venue_count
FROM cleaned_venues v
JOIN cleaned_complexes c
ON v.complex_id = c.complex_id
GROUP BY c.complex_name;

-- Get details of venues in a specific country (e.g., Chile)
SELECT venue_id, venue_name, city_name, country_name, timezone
FROM cleaned_venues
WHERE country_name = 'Chile';

-- Identify all venues and their timezones
SELECT venue_id, venue_name, timezone
FROM cleaned_venues;

-- Find complexes that have more than one venue
SELECT c.complex_name, COUNT(v.venue_id) AS venue_count
FROM cleaned_venues v
JOIN cleaned_complexes c
ON v.complex_id = c.complex_id
GROUP BY c.complex_name
HAVING COUNT(v.venue_id) > 1;

-- List venues grouped by country
SELECT country_name, COUNT(venue_id) AS venue_count
FROM cleaned_venues
GROUP BY country_name;

-- Find all venues for a specific complex (e.g., Nacional)
SELECT v.venue_id, v.venue_name
FROM cleaned_venues v
JOIN cleaned_complexes c
ON v.complex_id = c.complex_id
WHERE c.complex_name = 'Nacional';

-- Get all competitors with their rank and points.
SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
FROM cleaned_competitors comp
JOIN cleaned_competitor_rankings cr
ON comp.competitor_id = cr.competitor_id;

-- Find competitors ranked in the top 5
SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
FROM cleaned_competitors comp
JOIN cleaned_competitor_rankings cr
ON comp.competitor_id = cr.competitor_id
WHERE cr.rank_position BETWEEN 1 AND 5;

-- List competitors with no rank movement (stable rank)
SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.movement, cr.points
FROM cleaned_competitors comp
JOIN cleaned_competitor_rankings cr
ON comp.competitor_id = cr.competitor_id
WHERE cr.movement = 0;

-- Get the total points of competitors from a specific country (e.g., Croatia)
SELECT comp.country, SUM(cr.points) AS total_points
FROM cleaned_competitors comp
JOIN cleaned_competitor_rankings cr
ON comp.competitor_id = cr.competitor_id
WHERE comp.country = 'Croatia'
GROUP BY comp.country;

-- Count the number of competitors per country
SELECT comp.country, COUNT(comp.competitor_id) AS competitor_count
FROM cleaned_competitors comp
GROUP BY comp.country;

-- Find competitors with the highest points in the current week
SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
FROM cleaned_competitors comp
JOIN cleaned_competitor_rankings cr
ON comp.competitor_id = cr.competitor_id
WHERE cr.points = (
  SELECT MAX(points)
  FROM cleaned_competitor_rankings
);
