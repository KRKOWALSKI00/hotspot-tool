from xml.etree.ElementTree import tostring
import pandas as pd
import os
import numpy as np

def safe_rate(numerator, denominator):
    return numerator / denominator.replace(0, pd.NA)

def process_data(df, csv_path="charitable giving 2022.csv"):
    
    df["age_65_plus"] = (
        df["B01001_020E"] + #Male 65 to 66
        df["B01001_021E"] + #Male 67 to 69
        df["B01001_022E"] + #Male 70 to 74
        df["B01001_023E"] + #Male 75 to 79
        df["B01001_024E"] + #Male 80 to 84
        df["B01001_025E"] + #Male 85 and older
        df["B01001_044E"] + #Female 65 to 66
        df["B01001_045E"] + #Female 67 to 69
        df["B01001_046E"] + #Female 70 to 74
        df["B01001_047E"] + #Female 75 to 79
        df["B01001_048E"] + #Female 80 to 84
        df["B01001_049E"]   #Female 85 and older
    )
    
    total_pop = df["B01003_001E"] #Total Population

    df["age_density"] = safe_rate(df["age_65_plus"], total_pop) #65 and over/Total Population
    df["vision_rate"] = safe_rate(df["B18103_001E"], total_pop) #Total Vision Difficulty/Total Population
    df["income"] = df["B19013_001E"] #Median Household Income
    df["spanish_speaking_rate"] = safe_rate(df["B16004_003E"] + df["B16004_025E"] + df["B16004_047E"], total_pop) # Spanish speakers / Total Population
    df["population"] = total_pop

    # Get absolute path relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    full_csv_path = os.path.join(script_dir, csv_path)

    if not os.path.exists(full_csv_path):
        raise FileNotFoundError(f"Cannot find CSV file at {full_csv_path}")
    
    # Load charitable giving CSV
    df_giving = pd.read_csv(full_csv_path)
    df_giving["fips"] = df_giving["fips"].astype(str).str.zfill(5)

    # Merge with Census data
    df = df.merge(df_giving, on="fips", how="left")

    # Fill missing giving with 0
    df["charitable_giving"] = df["charitable_giving"].fillna(0) #Percent Reported Charitable Giving (IRS)
    
    # Log transform population to reduce LA County dominance
    # log1p used instead of log to safely handle any zeros
    # df["population"] = np.log1p(df["population"])
    
    for col in ["age_density"]:
        p99 = df[col].quantile(0.99)
        df[col] = df[col].clip(upper=p99)
    
    return df

def merge_club_counts(df, club_counts):
    """
    Merge lions club counts into the main county dataframe.
    Counties with no clubs get a 0.
    """
    df = df.merge(club_counts, on="fips", how="left")
    df["lions_clubs"] = df["lions_clubs"].fillna(0).astype(int)
    return df