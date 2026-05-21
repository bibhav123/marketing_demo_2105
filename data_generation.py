import random
from pathlib import Path

import numpy as np
import pandas as pd


def generate_marketing_data(n_rows: int = 500, random_state: int = 42, excel_path: str = "data/marketing_campaigns.xlsx") -> pd.DataFrame:
    """Generate a realistic marketing dataset and export it to Excel."""
    random.seed(random_state)
    np.random.seed(random_state)

    platforms = ["Meta", "Google", "LinkedIn"]
    audience_segments = [
        "Tech Bros 25-34",
        "Soccer Moms",
        "Health Nuts 35-44",
        "Eco Shoppers",
        "Finance Millennials",
        "Luxury Travelers",
        "Fitness Enthusiasts",
        "College Creatives",
        "Home Renovators",
        "Pet Parents",
    ]
    creatives = [
        "Summer Launch", "ROI Booster", "Bold Callout", "Social Proof", "Limited Offer",
        "New Arrival", "Storytelling", "Audience Magnet", "Conversion Play", "Clean Creative"
    ]

    data = []
    for idx in range(1, n_rows + 1):
        platform = random.choice(platforms)
        segment = random.choice(audience_segments)
        creative = random.choice(creatives)
        campaign_id = f"CMP-{idx:04d}"

        spend = round(np.random.uniform(500, 5000), 2)
        impressions = int(np.random.uniform(15000, 250000))
        base_ctr = np.random.uniform(0.007, 0.045)
        clicks = int(impressions * base_ctr)
        conversions = max(0, int(clicks * np.random.uniform(0.03, 0.16)))

        data.append({
            "Campaign ID": campaign_id,
            "Platform": platform,
            "Audience Segment": segment,
            "Ad Creative Name": creative,
            "Spend ($)": spend,
            "Impressions": impressions,
            "Clicks": clicks,
            "Conversions": conversions,
        })

    df = pd.DataFrame(data)

    # Intentionally skew performance for specific underperforming segments
    bad_segments = ["Tech Bros 25-34", "Luxury Travelers", "Home Renovators"]
    bad_mask = df["Audience Segment"].isin(bad_segments)
    df.loc[bad_mask, "Clicks"] = (df.loc[bad_mask, "Impressions"] * np.random.uniform(0.002, 0.006, size=bad_mask.sum())).astype(int)
    df.loc[bad_mask, "Conversions"] = (df.loc[bad_mask, "Clicks"] * np.random.uniform(0.01, 0.04, size=bad_mask.sum())).astype(int)
    df.loc[bad_mask, "Spend ($)"] = df.loc[bad_mask, "Spend ($)"] * np.random.uniform(1.1, 1.4, size=bad_mask.sum())

    # Derived metrics
    df["CTR"] = np.where(df["Impressions"] > 0, df["Clicks"] / df["Impressions"], 0)
    df["CPA"] = np.where(df["Conversions"] > 0, df["Spend ($)"] / df["Conversions"], np.nan)
    df["ROAS"] = np.where(df["Spend ($)"] > 0, df["Conversions"] * np.random.uniform(1.8, 4.2, len(df)) / df["Spend ($)"], np.nan)

    # Clean and format values
    df["CTR"] = df["CTR"].round(4)
    df["CPA"] = df["CPA"].round(2)
    df["ROAS"] = df["ROAS"].round(2)

    # Export to Excel
    output_path = Path(excel_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(output_path, index=False)

    return df


def load_marketing_data(excel_path: str = "data/marketing_campaigns.xlsx") -> pd.DataFrame:
    """Load the marketing dataset from Excel if available."""
    path = Path(excel_path)
    if path.exists():
        return pd.read_excel(path)
    return generate_marketing_data(excel_path=excel_path)
