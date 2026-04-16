import pandas as pd
import streamlit as st
 
@st.cache_data(show_spinner="Loading ZIP to county crosswalk...")
def load_zip_crosswalk(crosswalk_path="zip_county_crosswalk.csv"):
    """
    Load the HUD ZIP-to-county crosswalk from a local CSV file.
    Returns a dict mapping ZIP (5-digit str) -> FIPS (5-digit str).
    """
    df = pd.read_csv(crosswalk_path, dtype=str)
    df.columns = df.columns.str.lower().str.strip()
 
    # HUD columns are ZIP and COUNTY, res_ratio is residential address share
    df["zip"]    = df["zip"].str.zfill(5)
    df["county"] = df["county"].str.zfill(5)
    df["res_ratio"] = pd.to_numeric(df["res_ratio"], errors="coerce").fillna(0)
 
    # Where a ZIP spans multiple counties, keep the majority county
    df = df.sort_values("res_ratio", ascending=False).drop_duplicates(subset="zip")
 
    return dict(zip(df["zip"], df["county"]))
 
 
@st.cache_data(show_spinner="Loading Lions Club locations...")
def load_club_counts(csv_path="clubs.csv", zip_column="zip"):
    """
    Load a CSV of club ZIP codes, convert to FIPS using the local crosswalk,
    and return a DataFrame with one row per FIPS and a count of clubs.
    """
    df_clubs = pd.read_csv(csv_path, dtype=str)
    df_clubs.columns = df_clubs.columns.str.lower().str.strip()
 
    # Normalize ZIP — keep only first 5 digits
    df_clubs[zip_column] = df_clubs[zip_column].str.strip().str[:5].str.zfill(5)
 
    crosswalk = load_zip_crosswalk()
 
    df_clubs["fips"] = df_clubs[zip_column].map(crosswalk)
 
    unmatched = df_clubs["fips"].isna().sum()
    if unmatched > 0:
        print(f"[clubs] {unmatched} ZIP codes could not be matched to a county FIPS")
 
    club_counts = (
        df_clubs.dropna(subset=["fips"])
        .groupby("fips")
        .size()
        .reset_index(name="lions_clubs")
    )
 
    club_counts["fips"] = club_counts["fips"].str.zfill(5)
 
    return club_counts
 