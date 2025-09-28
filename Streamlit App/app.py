import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv


# Load environment variables

load_dotenv()
DB_HOST = os.getenv("MYSQL_HOST")
DB_PORT = int(os.getenv("MYSQL_PORT"))
DB_USER = os.getenv("MYSQL_USER")
DB_PASS = os.getenv("MYSQL_PASSWORD")
DB_NAME = os.getenv("MYSQL_DB")

# Database Connection Function using SQLAlchemy

def run_query(query):
    engine = create_engine(f"mysql+mysqlconnector://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
    df = pd.read_sql(query, engine)
    return df

# Queries

queries = {
    # Competitions
    "Competitions with Category": """SELECT c.competition_id, c.competition_name, cat.category_name
        FROM cleaned_competitions c
        JOIN cleaned_categories cat ON c.category_id = cat.category_id;""",
    "Competition Count per Category": """SELECT cat.category_name, COUNT(c.competition_id) AS competition_count
        FROM cleaned_competitions c
        JOIN cleaned_categories cat ON c.category_id = cat.category_id
        GROUP BY cat.category_name;""",
    "Doubles Competitions": """SELECT competition_id, competition_name
        FROM cleaned_competitions WHERE type = 'doubles';""",
    "Competitions by Category (ITF Men Example)": """SELECT competition_id, competition_name
        FROM cleaned_competitions WHERE category_id = (
          SELECT category_id FROM cleaned_categories WHERE category_name = 'ITF Men');""",
    "Parent vs Sub Competitions": """SELECT parent.competition_name AS parent_name, child.competition_name AS sub_competition
        FROM cleaned_competitions parent
        JOIN cleaned_competitions child ON parent.competition_id = child.parent_id
        WHERE child.parent_id IS NOT NULL;""",
    "Competition Types Distribution": """SELECT cat.category_name, c.type, COUNT(c.competition_id) AS competition_count
        FROM cleaned_competitions c
        JOIN cleaned_categories cat ON c.category_id = cat.category_id
        GROUP BY cat.category_name, c.type;""",
    "Top-Level Competitions": """SELECT competition_id, competition_name
        FROM cleaned_competitions WHERE parent_id IS NULL OR parent_id = '';""",

    # Venues
    "Venues with Complex": """SELECT v.venue_id, v.venue_name, c.complex_name
        FROM cleaned_venues v
        JOIN cleaned_complexes c ON v.complex_id = c.complex_id;""",
    "Venue Count per Complex": """SELECT c.complex_name, COUNT(v.venue_id) AS venue_count
        FROM cleaned_venues v
        JOIN cleaned_complexes c ON v.complex_id = c.complex_id
        GROUP BY c.complex_name;""",
    "Venues in Chile": """SELECT venue_id, venue_name, city_name, country_name, timezone
        FROM cleaned_venues WHERE country_name = 'Chile';""",
    "Venues and Timezones": """SELECT venue_id, venue_name, timezone FROM cleaned_venues;""",
    "Complexes with >1 Venue": """SELECT c.complex_name, COUNT(v.venue_id) AS venue_count
        FROM cleaned_venues v
        JOIN cleaned_complexes c ON v.complex_id = c.complex_id
        GROUP BY c.complex_name HAVING COUNT(v.venue_id) > 1;""",
    "Venues per Country": """SELECT country_name, COUNT(venue_id) AS venue_count
        FROM cleaned_venues GROUP BY country_name;""",
    "Venues in Nacional Complex": """SELECT v.venue_id, v.venue_name
        FROM cleaned_venues v
        JOIN cleaned_complexes c ON v.complex_id = c.complex_id
        WHERE c.complex_name = 'Nacional';""",

    # Competitors
    "Competitors with Rank and Points": """SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr ON comp.competitor_id = cr.competitor_id;""",
    "Top 5 Competitors": """SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr ON comp.competitor_id = cr.competitor_id
        WHERE cr.rank_position BETWEEN 1 AND 5;""",
    "Stable Rank Competitors": """SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.movement, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr ON comp.competitor_id = cr.competitor_id
        WHERE cr.movement = 0;""",
    "Total Points by Country (Croatia Example)": """SELECT comp.country, SUM(cr.points) AS total_points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr ON comp.competitor_id = cr.competitor_id
        WHERE comp.country = 'Croatia' GROUP BY comp.country;""",
    "Competitors per Country": """SELECT comp.country, COUNT(comp.competitor_id) AS competitor_count
        FROM cleaned_competitors comp GROUP BY comp.country;""",
    "Competitors with Highest Points": """SELECT comp.competitor_id, comp.name, comp.country, comp.country_code, comp.abbreviation, cr.rank_position, cr.points
        FROM cleaned_competitors comp
        JOIN cleaned_competitor_rankings cr ON comp.competitor_id = cr.competitor_id
        WHERE cr.points = (SELECT MAX(points) FROM cleaned_competitor_rankings);"""
}

# Insights

insights_comp = {
    "Competitions with Category": """This query joins competitions with their associated categories, providing a comprehensive mapping of how tennis tournaments are classified. Tennis is structured in multiple tiers, including ATP, WTA, ITF Men, ITF Women, and Junior tournaments. Each category represents not only a level of play but also distinct operational, logistical, and competitive frameworks. For instance, ATP and WTA events constitute the top professional tier, drawing international attention, sponsorship, and elite players. ITF Men and Women events act as developmental circuits, giving emerging talent a platform to gain ranking points, experience, and exposure. By linking competitions to categories, this query allows analysts to evaluate the diversity and distribution of tournaments across levels. Federations can identify gaps in specific regions or categories and prioritize the organization of events to maximize player development and audience engagement. Sponsors can align investments with prestigious or strategic events, and organizers can better plan schedules to avoid overlapping tournaments. Players and coaches benefit by understanding the available competition landscape, optimizing ranking points, travel, and competitive readiness. Finally, mapping competitions to categories ensures data integrity and enables comprehensive reporting and analytics across all tournament levels, forming the foundation for global tennis ecosystem analysis.""",
    "Competition Count per Category": """This query aggregates the number of competitions within each category, providing insight into the distribution of tournaments across professional and developmental tiers. The count reveals patterns of investment, player opportunities, and strategic focus by governing bodies. A higher concentration of ITF events indicates a strong grassroots ecosystem aimed at nurturing emerging talent, while fewer ATP or WTA events signal exclusivity and prestige. This distribution informs federations, sponsors, and broadcasters where competitive depth exists and where gaps may require intervention. Regions with fewer events may need targeted development programs to support player progression. Organizers can optimize resources, venue planning, and scheduling to prevent over-saturation or conflicts between tournaments. Understanding category distribution aids analysts in visualizing the pyramid-like structure of professional tennis, where a broad base of lower-tier tournaments supports elite events at the apex. Ultimately, this query enables strategic decision-making regarding investment, development priorities, and international tennis infrastructure planning, ensuring balanced growth across competitive levels.""",
    "Doubles Competitions": """Doubles competitions occupy a unique niche in tennis, emphasizing teamwork, coordination, and specialized strategies distinct from singles play. This query isolates tournaments focused on doubles, highlighting their scope within the tennis ecosystem. Though less commercially prominent, doubles events offer alternative pathways for player specialization and career longevity. By analyzing doubles competitions separately, federations and organizers can assess support for doubles players relative to strategic objectives. A high number indicates robust infrastructure and encouragement for team-based play, while fewer events suggest a niche market needing focused development. Doubles events often occur concurrently with singles tournaments, making scheduling and operational planning more complex. Insights from this query allow players and coaches to strategically plan participation, balancing singles and doubles commitments for optimal performance and ranking advancement. Sponsors can identify targeted engagement opportunities within this specialized domain. Overall, isolating doubles competitions ensures comprehensive understanding of tournament types, supporting equitable development, audience engagement, and global strategic planning.""",
    "Competitions by Category (ITF Men Example)": """Focusing on competitions within a single category, such as ITF Men, provides granular insight into developmental pathways for aspiring tennis professionals. The ITF Men’s circuit is foundational in nurturing young talent and serves as a stepping stone to higher-tier events like ATP Challengers and ATP Tour tournaments. By examining the number, location, and scheduling of ITF Men events, federations can evaluate regional strengths, identify underrepresented areas, and allocate resources effectively for player growth. Coaches and players can make informed decisions on tournament participation, travel logistics, and ranking optimization strategies. Sponsors and event organizers gain insight into emerging talent opportunities and investment potential. Mapping competitions within this category supports longitudinal analysis, tracking players’ progression through rankings. Governing bodies can plan development programs to ensure exposure and competitive opportunities for emerging players. Overall, this query enables detailed monitoring, strategy formulation, and holistic development planning within a critical tier of the tennis ecosystem.""",
    "Parent vs Sub Competitions": """This query highlights hierarchical relationships between tournaments, mapping parent competitions to sub-events. Prestigious tournaments, such as Grand Slams, feature multiple draws including singles, doubles, mixed doubles, and juniors. Understanding parent-sub relationships provides insights into event structure, resource allocation, and competitive pathways. Organizers can plan logistics, court allocation, scheduling, and broadcasting priorities efficiently. Analysts and federations benefit by examining participation patterns, athlete progression, and tournament interdependencies. Identifying these hierarchies ensures sub-competitions complement the main event rather than conflict. Players gain insight into scheduling choices, ranking opportunities, and exposure potential. Sponsors can assess the value of the entire tournament, considering both marquee and sub-competitions for targeted marketing. This relational view enhances understanding of tennis infrastructure, event complexity, and competitive progression.""",
    "Competition Types Distribution": """Counting competitions by category and type (singles, doubles, mixed) provides a detailed view of structural emphasis and cultural preferences across tournaments. Certain categories focus on singles due to commercial appeal, while others encourage doubles to develop team-based skills. Analyzing this distribution helps organizers, broadcasters, and federations allocate resources effectively, including scheduling courts, assigning referees, and planning promotional campaigns. It reveals global trends, highlighting regions where specific formats dominate, informing player development, coaching focus, and sponsorship targeting. For example, ITF circuits may emphasize doubles events, influencing training programs toward team strategies, whereas ATP/WTA circuits may prioritize singles. Understanding type distribution ensures balanced growth across formats, enhancing competitive diversity and audience engagement. This query supports advanced analytics for performance comparisons, emerging talent identification, and multi-format tournament optimization.""",
    "Top-Level Competitions": """Identifying competitions without parent IDs captures standalone or flagship events such as Grand Slams, national championships, or high-prestige international tournaments. These top-level competitions form the backbone of professional tennis, attracting elite players, media coverage, and sponsorship investment. Analysts can focus on flagship event performance, audience reach, and global strategic importance. Organizers benefit by prioritizing resources, scheduling, and marketing efforts for maximum visibility and efficiency. Players and coaches gain insight into high-impact events crucial for ranking advancement and career development. Longitudinal analysis of these events supports tracking performance, audience engagement, and historical prestige. Sponsors and federations can benchmark tournament significance, plan partnerships, and maintain the prominence of top-tier events. Overall, this query provides foundational understanding of elite competition structures, supporting planning, analytics, and strategic decision-making."""
}

insights_venue = {
    "Venues with Complex": """This query links tennis venues with their parent complexes, providing a clear understanding of where matches are staged and how facilities are structured. Many professional tournaments span complexes with multiple venues, courts, and support infrastructure. Mapping venues to complexes allows federations, organizers, and analysts to assess logistical and operational dynamics such as court utilization, event scheduling, and player movement. Complex-linked venues are often capable of hosting large-scale events with simultaneous matches across categories. This information helps identify resource bottlenecks, optimize scheduling, and improve fan experience. Sponsors can leverage complex data to target higher-attendance venues, while players and coaches can plan training and competition strategies effectively. Overall, this query supports comprehensive understanding of tennis infrastructure, operational planning, and strategic resource allocation for efficient tournament execution.""",
    "Venue Count per Complex": """This query aggregates the number of venues within each complex, providing insight into tennis infrastructure scale and capacity. Complexes with multiple venues indicate centralized hubs capable of hosting large tournaments with simultaneous matches, practice sessions, and multiple categories. High venue counts suggest well-developed infrastructure supporting smooth multi-day events and audience engagement. Organizers can optimize court scheduling, staffing, and logistics, while federations can identify elite hubs versus those needing expansion. Players benefit from better preparation facilities, and sponsors and broadcasters can prioritize high-visibility complexes. Comparing venue counts across complexes provides strategic insight into facility distribution regionally and internationally, guiding investments and tournament planning.""",
    "Venues in Chile": """This query filters venues in Chile, providing a localized perspective on infrastructure distribution. By analyzing venues geographically, federations can assess competitive space availability across regions, identify gaps, and plan development initiatives to increase access. Regional venue distribution informs tournament planning, ensuring equitable opportunities for players and audiences. City and country-level venue data is essential for international scheduling, travel logistics, and managing time zones. Organizers can evaluate which cities are suitable for high-profile tournaments, while sponsors and broadcasters gain market insights. Players can plan competition schedules and travel efficiently. Overall, analyzing venues by country ensures informed national tennis strategy, resource allocation, and growth planning.""",
    "Venues and Timezones": """This query lists venues with their time zones, critical for international tournament planning. Tennis attracts global audiences, players, and media, making local time zone awareness essential for scheduling matches, broadcasting, and coordination across regions. Aligning match times with peak viewership improves engagement and revenue. Timezone analysis prevents conflicts between overlapping international tournaments and aids staff, logistics, and player accommodations. Federations can optimize calendars, sponsors plan live coverage and campaigns, and player performance is safeguarded against jet lag. Accurate timezone mapping ensures operational efficiency, audience engagement, and competitive fairness.""",
    "Complexes with >1 Venue": """This query identifies complexes hosting multiple venues, highlighting facilities that support large-scale or multi-category tournaments. Multiple venues allow simultaneous matches, efficient practice sessions, and better crowd management. Federations and organizers can optimize staffing, court maintenance, and spectator flow. Multi-venue complexes enhance player experience, offering ample warm-up and practice courts. Sponsors and broadcasters gain higher visibility and engagement, as larger events attract media coverage. Identifying multi-venue complexes aids benchmarking infrastructure and strategic investment. Insights support regional and national tennis development, aligning facility capabilities with tournament demand for operational efficiency and audience satisfaction.""",
    "Venues per Country": """This query aggregates venues by country, offering a global perspective on tennis infrastructure. High venue counts indicate investment in development, robust grassroots programs, and ample competitive opportunities. Low counts suggest areas needing strategic development, improved infrastructure, or talent identification initiatives. Federations can benchmark programs and allocate resources efficiently. Sponsors and broadcasters target regions with higher venue density for engagement and events. Players gain insight into travel planning, tournament selection, and competitive exposure. Comparing distribution across countries enables international benchmarking, informing strategic planning, resource allocation, and sustainable global tennis growth.""",
    "Venues in Nacional Complex": """This query focuses on the Nacional Complex, providing granular insights into its internal structure and venue distribution. Examining a single complex supports operational planning, tournament scheduling, resource allocation, and facility management. Organizers can assess court availability and suitability for multiple event types. Players gain knowledge of practice areas and match environments. Federations and sponsors assess the complex’s potential for high-profile events or as a development hub. Benchmarking against international standards informs infrastructure upgrades. Overall, this query ensures comprehensive understanding of a key facility, supporting strategic decisions, event execution, and tennis development planning."""
}

insights_competitor = {
    "Competitors with Rank and Points": """This query provides a comprehensive view of all competitors with their rankings and points, offering a detailed snapshot of the competitive tennis landscape. Rankings reflect skill, consistency, and participation across tournaments, while points quantify achievements. Federations can identify emerging talent, assess national performance, and plan support programs. Sponsors target high-potential players for endorsements. Coaches benchmark progress, analyze gaps, and strategize training. Ranking and point distribution aids tournament seeding and fairness. Fans and analysts track progress, compare players globally, and identify dominance clusters. Overall, this query bridges quantitative performance metrics with qualitative insights, informing stakeholders at all levels.""",
    "Top 5 Competitors": """This query isolates the top five ranked players, highlighting elite performers dominating professional tennis. Sponsors see high-visibility candidates for endorsements and marketing campaigns. Tournament organizers seed draws to maintain competitive integrity. Coaches and federations benchmark against top-tier performance. Analysts predict outcomes and monitor streaks. Fans track career trajectories and high-profile matchups. Studying top players provides insights into training programs, coaching methodologies, and development pipelines that produce elite talent. This concentrated dataset forms the basis for storytelling, reporting, and strategic decision-making.""",
    "Stable Rank Competitors": """This query identifies competitors with no rank movement, offering insight into stability within professional tennis. Stable ranks indicate consistent performance, limited participation, or plateaued development. Federations and coaches distinguish reliable players from those needing support. Sponsors assess performance reliability. Studying stability across countries reveals systemic strengths or weaknesses in training programs. Stability analysis complements broader ranking trends, helping forecast talent growth and monitor seasoned performers. Overall, this query provides a critical lens for evaluating consistency, career trajectories, and development opportunities.""",
    "Total Points by Country (Croatia Example)": """This query aggregates competitor points for a country, highlighting national tennis strength. Summing points reflects depth and quality of the country’s tennis program. Federations benchmark against global competitors, identify development priorities, and allocate resources effectively. Sponsors assess market potential. Comparing total points across countries reveals global competitiveness, highlighting regions producing high-performing athletes versus emerging markets. This data supports talent scouting and strategic development planning, underscoring the interplay between individual achievements and national impact in tennis.""",
    "Competitors per Country": """This query counts competitors per country, offering a quantitative view of global tennis participation. High counts indicate strong development pipelines, coaching investment, and active engagement. Low counts highlight areas needing strategic interventions. Federations benchmark national programs, optimize resources, and promote equitable development. Sponsors target high-density regions for marketing. Event organizers use this data for scheduling and logistics. Players and coaches evaluate regional competitiveness and plan international exposure. Overall, this query highlights global participation trends, development hotspots, and growth opportunities.""",
    "Competitors with Highest Points": """This query identifies the player(s) with the highest points, representing elite achievement. Federations, coaches, sponsors, and analysts use this to benchmark excellence. High-point competitors dominate tournaments, attract media, and set performance standards. Monitoring these players informs coaching, career progression, and sponsorship decisions. Analysts use this data for storytelling, trend analysis, and predictive insights. Overall, the query emphasizes elite performance, consistency, and competitive achievement in professional tennis."""
}

# Chart Generation Functions

def generate_competition_chart(df, query_name):
    if df.empty:
        st.info(f"No data returned for {query_name}")
        return
    fig = None
    if query_name == "Competitions with Category":
        plot_df = df.groupby("category_name")["competition_id"].count().reset_index()
        fig = px.bar(plot_df, x="category_name", y="competition_id", color="category_name",
                     title="Number of Competitions per Category")
    elif query_name == "Competition Count per Category":
        fig = px.bar(df, x="category_name", y="competition_count", color="category_name",
                     title="Competition Count per Category")
    elif query_name == "Doubles Competitions":
        fig = px.bar(df, x="competition_name", y="competition_id", color="competition_name",
                     title="Doubles Competitions")
    elif query_name == "Competitions by Category (ITF Men Example)":
        fig = px.bar(df, x="competition_name", y="competition_id", color="competition_name",
                     title="ITF Men Competitions")
    elif query_name == "Parent vs Sub Competitions":
        plot_df = df.groupby("parent_name")["sub_competition"].count().reset_index()
        fig = px.bar(plot_df, x="parent_name", y="sub_competition", color="parent_name",
                     title="Parent vs Sub Competitions Count")
    elif query_name == "Competition Types Distribution":
        fig = px.bar(df, x="category_name", y="competition_count", color="type",
                     title="Competition Types Distribution by Category")
    elif query_name == "Top-Level Competitions":
        fig = px.bar(df, x="competition_name", y="competition_id", color="competition_name",
                     title="Top-Level Competitions")
    if fig:
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("#### Insight")
        st.write(insights_comp[query_name])

def generate_venue_chart(df, query_name):
    if df.empty:
        st.info(f"No data returned for {query_name}")
        return
    fig = None
    if query_name in ["Venues with Complex"]:
        plot_df = df.groupby("complex_name")["venue_id"].count().reset_index()
        fig = px.bar(plot_df, x="complex_name", y="venue_id", color="complex_name",
                     title="Number of Venues per Complex")
    elif query_name in ["Venue Count per Complex", "Complexes with >1 Venue"]:
        fig = px.bar(df, x=df.columns[0], y=df.columns[1], color=df.columns[0], title=query_name)
    elif query_name == "Venues in Chile":
        plot_df = df.groupby("city_name")["venue_id"].count().reset_index()
        fig = px.bar(plot_df, x="city_name", y="venue_id", color="city_name",
                     title="Venues per City in Chile")
    elif query_name == "Venues and Timezones":
        plot_df = df.groupby("timezone")["venue_id"].count().reset_index()
        fig = px.bar(plot_df, x="timezone", y="venue_id", color="timezone",
                     title="Venues by Timezone")
    elif query_name == "Venues per Country":
        fig = px.bar(df, x="country_name", y="venue_count", color="country_name",
                     title="Venues per Country")
    elif query_name == "Venues in Nacional Complex":
        fig = px.bar(df, x="venue_name", y="venue_id", color="venue_name",
                     title="Venues in Nacional Complex")
    if fig:
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("#### Insight")
        st.write(insights_venue[query_name])

def generate_competitor_chart(df, query_name):
    if df.empty:
        st.info(f"No data returned for {query_name}")
        return
    cols = df.columns.tolist()
    fig = None
    if "points" in cols and "name" in cols:
        plot_df = df.sort_values(by="points", ascending=False).head(10)
        fig = px.bar(plot_df, x="name", y="points", color="country", title=f"{query_name} (Top 10 shown)")
    elif pd.api.types.is_numeric_dtype(df[cols[-1]]):
        fig = px.bar(df, x=cols[0], y=cols[-1], color=cols[0], title=query_name)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("#### Insight")
        st.write(insights_competitor[query_name])

# Streamlit UI

st.set_page_config(page_title="Tennis Data Analytics", layout="wide")
st.markdown("""
<style>
/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #2f2f2f;
    color: white;
}
/* Sidebar text color */
[data-testid="stSidebar"] div, 
[data-testid="stSidebar"] span, 
[data-testid="stSidebar"] h2, 
[data-testid="stSidebar"] h3 {
    color: red !important;
}
/* App title and headings color */
h1, h2, h3, h4, h5, h6 {
    color: white !important;
}
/* Normal text color in app */
body, .stApp {
    background-color: #616161FF;
    color: white !important;
}
/* KPI metrics color */
[data-testid="metric-container"] span[data-testid="stMetricLabel"],
[data-testid="metric-container"] span[data-testid="stMetricValue"],
[data-testid="metric-container"] span[data-testid="stMetricDelta"] {
    color: black !important;
}
</style>
""", unsafe_allow_html=True)

st.title("🎾 Tennis Data Analytics Dashboard")

menu = st.sidebar.selectbox(
    "Navigation",
    ["🏠 Homepage Dashboard", "🏆 Competitions", "🏟️ Venues & Complexes", "👤 Competitors & Rankings"]
)

# Homepage
if menu == "🏠 Homepage Dashboard":
    st.subheader("Dashboard Overview")
    competitors_df = run_query(queries["Competitors with Rank and Points"])
    countries_df = run_query(queries["Competitors per Country"])
    highest_points_df = run_query(queries["Competitors with Highest Points"])

    total_competitors = competitors_df["competitor_id"].nunique()
    total_countries = countries_df["country"].nunique()
    max_points = int(highest_points_df["points"].max())

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Competitors", total_competitors)
    col2.metric("Countries Represented", total_countries)
    col3.metric("Highest Points", max_points)

    st.markdown("### Competitors per Country")
    fig = px.bar(countries_df, x="country", y="competitor_count", color="country", title="Competitors by Country")
    st.plotly_chart(fig, use_container_width=True)
    st.info("Global overview of tennis competitors, diversity, and performance.")

# Competitions
elif menu == "🏆 Competitions":
    st.subheader("Competition Insights")
    selected_query = st.selectbox("Select Competition Query", list(queries.keys())[:7])
    df = run_query(queries[selected_query])
    st.dataframe(df)
    generate_competition_chart(df, selected_query)

# Venues
elif menu == "🏟️ Venues & Complexes":
    st.subheader("Venue & Complex Insights")
    selected_query = st.selectbox("Select Venue Query", list(queries.keys())[7:14])
    df = run_query(queries[selected_query])
    st.dataframe(df)
    generate_venue_chart(df, selected_query)

# Competitors
elif menu == "👤 Competitors & Rankings":
    st.subheader("Competitor & Ranking Insights")
    selected_query = st.selectbox("Select Competitor Query", list(queries.keys())[14:])
    df = run_query(queries[selected_query])
    st.dataframe(df)
    generate_competitor_chart(df, selected_query)