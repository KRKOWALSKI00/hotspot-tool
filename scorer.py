import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
 
SCORE_COLS = [
    "age_density",
    "income",
    "vision_rate",
    "charitable_giving",
    "population",
    "spanish_speaking_rate",
    "lions_clubs",
]

# Maps 2-digit state FIPS to postal abbreviation for Plotly state choropleth
FIPS_TO_STATE = {
    "01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT",
    "10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL",
    "18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD",
    "25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE",
    "32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND",
    "39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD",
    "47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV",
    "55":"WI","56":"WY","72":"PR",
}

def normalize(df, cols):
    """
    Min-max scale each column independently to [0, 1].
    NaNs are filled with the column median *before* scaling so they don't
    skew the range, and counties with missing data still get a score.
    """
    df = df.copy()
    
    # Drop columns that are missing entirely or all-NaN
    missing = [c for c in cols if c not in df.columns]
    if missing:
        print(f"[scorer] WARNING: columns not in dataframe, skipping: {missing}")
 
    all_nan = [c for c in cols if c in df.columns and df[c].isna().all()]
    if all_nan:
        print(f"[scorer] WARNING: columns are entirely NaN, skipping: {all_nan}")
 
    usable = [c for c in cols if c in df.columns and not df[c].isna().all()] 
    
    for col in usable:
        median_val = df[col].median()
        df[col] = df[col].fillna(median_val)  
    
    scaler = MinMaxScaler()
    df[usable] = scaler.fit_transform(df[usable])
    return df, usable

def compute_score(df, weights):

    df, available_cols = normalize(df, SCORE_COLS)

    total_weight = sum(weights.values())
    if total_weight == 0:
        df["score"] = 0.0
        return df.sort_values("score", ascending=False)
    
    weight_map = {
        "age_density":           weights.get("age", 0),
        "income":                weights.get("income", 0),
        "vision_rate":           weights.get("vision", 0),
        "charitable_giving":     weights.get("giving", 0),
        "population":            weights.get("pop", 0),
        "spanish_speaking_rate": weights.get("spanish", 0),
        "lions_clubs":           weights.get("lions", 0),
    }
    
    df["score"] = sum(
        weight_map[col] * df[col]
        for col in available_cols
    ) / total_weight

    return df.sort_values("score", ascending=False)

def compute_state_score(scored_df):
    df = scored_df.copy()

    df["state_fips"] = df["fips"].str[:2]
    df["state_abbr"] = df["state_fips"].map(FIPS_TO_STATE)

    state_scores = (
        df.groupby(["state_fips", "state_abbr"])["score"]
        .mean()
        .reset_index()
    )
    state_scores.columns = ["state_fips", "state_abbr", "state_score"]
    state_scores = state_scores.sort_values("state_score", ascending=False).reset_index(drop=True)
    state_scores["rank"] = state_scores.index + 1

    return state_scores