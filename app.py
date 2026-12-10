
import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Netflix Data Analysis Dashboard",
    page_icon="🎬",
    layout="wide"
)

# ---------------- LOAD DATA ----------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(BASE_DIR, "netflix_cleaned.csv"))

df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #101010;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #191919;
}
h1, h2, h3 {
    color: #E50914 !important;
}
[data-testid="stMetric"] {
    background-color: #202020;
    border: 1px solid #E50914;
    padding: 18px;
    border-radius: 12px;
}
[data-testid="stMetricValue"] {
    color: white;
}
div.stButton > button {
    background-color: #E50914;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ----------------

st.markdown(
    "<h1 style='text-align:center;'>🎬 NETFLIX ANALYTICS DASHBOARD</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;color:gray;'>Interactive Netflix Content Analysis</p>",
    unsafe_allow_html=True
)

st.divider()

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.title("🎯 Dashboard Filters")

content_types = ["All"] + sorted(df['type'].dropna().unique().tolist())
selected_type = st.sidebar.selectbox("Content Type", content_types)

countries = sorted(
    [c for c in df['country'].unique() if c != "Unknown"]
)
selected_country = st.sidebar.selectbox(
    "Country",
    ["All"] + countries
)

ratings = sorted(
    [r for r in df['rating'].unique() if r != "Unknown"]
)
selected_rating = st.sidebar.selectbox(
    "Rating",
    ["All"] + ratings
)

years = sorted(df['release_year'].dropna().unique().tolist())
selected_year = st.sidebar.selectbox(
    "Release Year",
    ["All"] + years,
    index=0
)

# ---------------- FILTER DATA ----------------

filtered_df = df.copy()

if selected_type != "All":
    filtered_df = filtered_df[
        filtered_df['type'] == selected_type
    ]

if selected_country != "All":
    filtered_df = filtered_df[
        filtered_df['country'].str.contains(
            selected_country, regex=False, na=False
        )
    ]

if selected_rating != "All":
    filtered_df = filtered_df[
        filtered_df['rating'] == selected_rating
    ]

if selected_year != "All":
    filtered_df = filtered_df[
        filtered_df['release_year'] == selected_year
    ]

# ---------------- KPI CARDS ----------------

total_titles = len(filtered_df)
total_movies = (filtered_df['type'] == "Movie").sum()
total_shows = (filtered_df['type'] == "TV Show").sum()
total_countries = filtered_df[
    filtered_df['country'] != "Unknown"
]['country'].str.split(', ').explode().nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric("🎬 Total Titles", f"{total_titles:,}")
col2.metric("🍿 Movies", f"{total_movies:,}")
col3.metric("📺 TV Shows", f"{total_shows:,}")
col4.metric("🌍 Countries", f"{total_countries:,}")

st.divider()

# ---------------- CHART 1 ----------------

left, right = st.columns(2)

with left:
    st.subheader("Movies vs TV Shows")

    type_data = filtered_df['type'].value_counts().reset_index()
    type_data.columns = ['Type', 'Count']

    fig = px.pie(
        type_data,
        names='Type',
        values='Count',
        hole=0.55,
        color_discrete_sequence=['#E50914', '#564D4D']
    )

    fig.update_layout(
        paper_bgcolor="#101010",
        plot_bgcolor="#101010",
        font_color="white"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- CHART 2 ----------------

with right:
    st.subheader("Top 10 Genres")

    genres = (
        filtered_df['listed_in']
        .dropna()
        .str.split(', ')
        .explode()
        .value_counts()
        .head(10)
        .reset_index()
    )

    genres.columns = ['Genre', 'Count']

    fig = px.bar(
        genres,
        x='Count',
        y='Genre',
        orientation='h',
        color='Count',
        color_continuous_scale=['#7A0000', '#E50914']
    )

    fig.update_layout(
        paper_bgcolor="#101010",
        plot_bgcolor="#101010",
        font_color="white",
        coloraxis_showscale=False,
        yaxis={'categoryorder':'total ascending'}
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ---------------- CHART 3 ----------------

left, right = st.columns(2)

with left:
    st.subheader("Top 10 Countries")

    country_data = (
        filtered_df[filtered_df['country'] != 'Unknown']['country']
        .str.split(', ')
        .explode()
        .value_counts()
        .head(10)
        .reset_index()
    )

    country_data.columns = ['Country', 'Count']

    fig = px.bar(
        country_data,
        x='Country',
        y='Count',
        color='Count',
        color_continuous_scale=['#7A0000', '#E50914']
    )

    fig.update_layout(
        paper_bgcolor="#101010",
        plot_bgcolor="#101010",
        font_color="white",
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- CHART 4 ----------------

with right:
    st.subheader("Content Ratings")

    rating_data = (
        filtered_df['rating']
        .value_counts()
        .head(10)
        .reset_index()
    )

    rating_data.columns = ['Rating', 'Count']

    fig = px.bar(
        rating_data,
        x='Rating',
        y='Count',
        color='Count',
        color_continuous_scale=['#7A0000', '#E50914']
    )

    fig.update_layout(
        paper_bgcolor="#101010",
        plot_bgcolor="#101010",
        font_color="white",
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# ---------------- CHART 5 ----------------

st.subheader("Content Release Year Analysis")

year_data = (
    filtered_df['release_year']
    .value_counts()
    .sort_index()
    .reset_index()
)

year_data.columns = ['Year', 'Titles']

fig = px.line(
    year_data,
    x='Year',
    y='Titles',
    markers=True,
    color_discrete_sequence=['#E50914']
)

fig.update_layout(
    paper_bgcolor="#101010",
    plot_bgcolor="#101010",
    font_color="white"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- DATA TABLE ----------------

st.divider()

st.subheader("Netflix Content Details")

st.dataframe(
    filtered_df[
        ['show_id', 'type', 'title', 'director',
         'country', 'release_year', 'rating', 'duration']
    ],
    use_container_width=True,
    hide_index=True
)

# ---------------- FOOTER ----------------

st.markdown("""
<hr>
<p style='text-align:center;color:gray;'>
Netflix Data Analysis | Data Science Project
</p>
""", unsafe_allow_html=True)
