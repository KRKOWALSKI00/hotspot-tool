import streamlit as st
import pandas as pd
import plotly.express as px

from census_client import fetch_county_data
from processor import process_data, merge_club_counts
from scorer import compute_score, compute_state_score
from clubs import load_club_counts

st.set_page_config(layout="wide")
st.title("US County/State Opportunity Hotspot Tool")

# Sidebar weights
st.sidebar.header("Adjust Category Weights")

age_w = st.sidebar.slider("Age 65+ Weight", 0.0, 1.0, 1.0)
income_w = st.sidebar.slider("Income: 150k+ Weight", 0.0, 1.0, 0.6)
vision_w = st.sidebar.slider("Vision Difficulty Weight", 0.0, 1.0, 0.5)
charitable_giving_w = st.sidebar.slider("Charitable Donations Weight", 0.0, 1.0, 1.0)
lions_w = st.sidebar.slider("Lions Clubs Weight", 0.0, 1.0, 1.0)
population_w = st.sidebar.slider("Population Weight", 0.0, 1.0, 0.50)
spanish_w = st.sidebar.slider("Spanish Speaking Population Weight", 0.0, 1.0, 0.25)

with st.sidebar.expander("Notes"):
    st.markdown("""
    **Data Sources**
    - IRS SOI 2022
    - ACS 5-Year 2024

    **Methodology**  \n
    Score = weighted normalized variables
    """)

weights = {
    "age": age_w,
    "income": income_w,
    "vision": vision_w,
    "giving": charitable_giving_w,
    "lions":   lions_w,
    "pop": population_w,
    "spanish": spanish_w,
}

@st.cache_data
def load_data():
    df = fetch_county_data()
    df = process_data(df)
    club_counts = load_club_counts("lions clubs by county.csv")
    df = merge_club_counts(df, club_counts)
    return df

df = load_data()
scored = compute_score(df.copy(), weights)
state_df = compute_state_score(scored)

# ── County view ──────────────────────────────────────────────────────────────
st.subheader("County View")
 
col1, col2 = st.columns([2, 1])
 
with col1:
    fig_county = px.choropleth(
        scored,
        geojson="https://raw.githubusercontent.com/uscensusbureau/citysdk/master/v2/GeoJSON/500k/2022/county.json",
        locations="fips",
        featureidkey="properties.GEOID",
        color="score",
        color_continuous_scale="Viridis",
        scope="usa",
        labels={"score": "Composite Score"},
        hover_data={"NAME": True, "score": ":.3f"},
    )
    fig_county.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig_county, width="stretch")
 
with col2:
    st.markdown("**Top 20 Counties**")
    top20 = scored[["NAME", "score"]].head(20).reset_index(drop=True)
    top20.insert(0, "rank", range(1, len(top20) + 1))
    st.dataframe(top20, width="stretch", hide_index=True)
    
# ── State view ───────────────────────────────────────────────────────────────
st.subheader("State View")
 
col3, col4 = st.columns([2, 1])
 
with col3:
    fig_state = px.choropleth(
        state_df,
        locations="state_abbr",
        locationmode="USA-states",
        color="state_score",
        color_continuous_scale="Viridis",
        scope="usa",
        labels={"state_score": "State Score"},
        hover_data={"state_abbr": True, "state_score": ":.3f"},
    )
    fig_state.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
    st.plotly_chart(fig_state, width="stretch")
 
with col4:
    st.markdown("**All States Ranked**")
    st.dataframe(
        state_df[["rank", "state_abbr", "state_score"]].rename(
            columns={"state_abbr": "State", "state_score": "Score"}
        ),
        width="stretch",
        hide_index=True,
    )