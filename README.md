# US County Opportunity Hotspot Tool

A Streamlit-based interactive mapping tool that identifies high-opportunity counties and states across the United States using U.S. Census and IRS data. Built to help analysts and organizations prioritize geographic markets based on customizable demographic and economic indicators.

---

## What It Does

The tool pulls live county-level data from the U.S. Census Bureau's American Community Survey (ACS) and combines it with IRS charitable giving data to score every county in the country across six dimensions. Users can adjust the weight of each dimension in real time using sidebar sliders, and the map updates instantly to reflect those priorities.

Scores are displayed at both the **county level** and the **state level**, each with an interactive choropleth map and a ranked table.

---

## Data Sources

| Source | Dataset | Year |
|--------|---------|------|
| U.S. Census Bureau | American Community Survey (ACS) 5-Year Estimates | 2024 |
| IRS Statistics of Income (SOI) | Charitable Contributions by County | 2022 |

---

## Scoring Variables

Each variable is independently min-max normalized to a 0–1 scale before scoring, so no single variable dominates due to differences in magnitude. State scores are computed as a simple average of all county scores within that state.

| Variable | Description | Census Table |
|----------|-------------|--------------|
| Age 65+ Density | Share of county population aged 65 and older | B01001 |
| Median Household Income | Median household income in the past 12 months | B19013 |
| Vision Difficulty Rate | Share of population with vision difficulty | B18103 |
| Charitable Giving | Percent of tax filers reporting charitable donations | IRS SOI |
| Population | Total county population (log-transformed) | B01003 |
| Spanish Speaking Rate | Share of population that speaks Spanish at home | B16004 |

---

## How to Use

1. Open the app in your browser
2. Use the **sidebar sliders** to set the weight for each variable (0 = ignored, 1 = full weight)
3. The **county map** updates to show composite scores across all ~3,100 US counties
4. The **state map** shows each state's average score across its counties
5. Use the ranked tables on the right to identify the top counties and states

---

## Methodology

**Normalization:** Each variable is scaled independently to [0, 1] using min-max normalization. Age density is winsorized at the 99th percentile to handle anomalies like Loving County, TX.

**Scoring:** The composite score is a weighted average of all normalized variables, divided by the sum of active weights so the score always stays in [0, 1] regardless of slider configuration.

**State Rollup:** State scores are the simple mean of all county scores within that state.

**Missing Data:** Counties with suppressed or missing Census values (reported as -666666666 by the API) are treated as NaN. Missing values are filled with the national median for that variable before scoring.

---

## Setup & Local Development

### Requirements

- Python 3.9+
- A [Census API key](https://api.census.gov/data/key_signup.html) (free)

### Installation

```bash
git clone https://github.com/yourusername/hotspot-tool.git
cd hotspot-tool
python -m venv hotspot_env
hotspot_env\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Configuration

Create a `.streamlit/secrets.toml` file in the project root:

```toml
CENSUS_API_KEY = "your_census_api_key_here"
```

### Run

```bash
streamlit run app.py
```

---

## Deployment

The app is deployed via [Streamlit Community Cloud](https://share.streamlit.io). To deploy your own instance, push to a public GitHub repository and connect it at `share.streamlit.io`. Add your Census API key in the Streamlit Cloud secrets manager under the key `CENSUS_API_KEY`.
