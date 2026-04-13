# census_client.py

import requests
import pandas as pd
import streamlit as st
from config import CENSUS_API_KEY, ACS_YEAR

# Load API key from environment variable for safety
API_KEY = CENSUS_API_KEY
if not API_KEY:
    st.error("CENSUS_API_KEY not found in environment variables!")

CENSUS_MISSING_SENTINEL = -666666666

# List all columns your processor.py will need
COLUMNS = [
    "NAME",
    "B01001_001E",  # Total population
    "B01001_020E",  # Male 20-24
    "B01001_021E",  # Male 25-29
    "B01001_022E",  # Male 30-34 (example)
    "B01001_022E",
    "B01001_023E",
    "B01001_024E",
    "B01001_025E",
    "B01001_044E",
    "B01001_045E",
    "B01001_046E",
    "B01001_047E",
    "B01001_048E",
    "B01001_049E",
    "B18103_001E",
    "B01003_001E",
    "B19013_001E",
    "B16004_003E",  # Spanish speakers age 5-17
    "B16004_025E",  # Spanish speakers age 18-64  
    "B16004_047E",  # Spanish speakers age 65+
    # Add more columns here as needed
]

@st.cache_data(show_spinner=True)
def fetch_county_data():
    """
    Fetch county-level population data from ACS 2024, including all needed columns.
    """
    unique_cols = list(dict.fromkeys(COLUMNS))
    variables = ",".join(unique_cols)
    url = f"https://api.census.gov/data/{ACS_YEAR}/acs/acs5?get={variables}&for=county:*&key={API_KEY}"

    r = requests.get(url)

    if r.status_code != 200:
        st.error(f"Census API request failed ({r.status_code}):\n{r.text}")
        return pd.DataFrame()

    try:
        data = r.json()
    except ValueError:
        st.error(f"Response not valid JSON:\n{r.text}")
        return pd.DataFrame()

    columns = data[0]
    rows = data[1:]
    df = pd.DataFrame(rows, columns=columns)
    df = df.loc[:, ~df.columns.duplicated()]
    # Convert numeric columns
    numeric_cols = [c for c in COLUMNS if c != "NAME"]
    for col in numeric_cols:
        if col in df.columns and isinstance(df[col], (pd.Series, list, tuple)):
            df[col] = pd.to_numeric(df[col], errors="coerce")
            # Census uses -666666666 as a missing/suppressed sentinel
            df[col] = df[col].where(df[col] != CENSUS_MISSING_SENTINEL, other=pd.NA)
            df[col] = df[col].where(df[col] >= 0, other=pd.NA)
        else:
            # If the column is missing, create it with default 0
            df[col] = pd.NA
    df["fips"] = df["state"].str.zfill(2) + df["county"].str.zfill(3)
    return df

def load_data():
    """
    Wrapper to call cached data.
    """
    df = fetch_county_data()
    if df.empty:
        st.warning("No data loaded. Check your API key and network connection.")
    return df