import time

import pandas as pd


def get_underperformers(df: pd.DataFrame, threshold_cpa: float = 50.0, threshold_ctr: float = 0.005) -> pd.DataFrame:
    """Flag underperforming rows based on CPA and CTR thresholds."""
    underperformers = df[(df["CPA"] > threshold_cpa) | (df["CTR"] < threshold_ctr)].copy()
    underperformers = underperformers.sort_values(["CPA", "CTR"], ascending=[False, True])
    return underperformers


def simulate_agent_copy(segment_name: str, df: pd.DataFrame) -> tuple[str, list[dict[str, str]]]:
    """Simulate a marketing AI agent analyzing the segment and generating new ad copy."""
    row = df[df["Audience Segment"] == segment_name].iloc[0]
    analysis = (
        f"The current creative for {segment_name} is underperforming because this audience shows low engagement "
        f"(CTR={row['CTR']:.2%}) and a high acquisition cost (CPA=${row['CPA']:.2f}). "
        "They need clearer benefit messaging, stronger social proof, and a more relevant offer."
    )

    variants = [
        {
            "Headline": f"Make Every Click Count for {segment_name}",
            "Primary Text": (
                "Tailor this campaign to the exact lifestyle and priorities of your audience, using clear value cues "
                "and a strong call to action."
            ),
        },
        {
            "Headline": "Stop Losing Momentum with Weak Creative",
            "Primary Text": (
                "Reframe the message around fast results and confidence. Your audience wants proof that this works for people like them."
            ),
        },
        {
            "Headline": "Trusted by Customers Who Want Better ROI",
            "Primary Text": (
                "Showcase outcomes, relatable user success, and a direct next step designed for high-intent buyers."
            ),
        },
    ]
    return analysis, variants


def build_budget_reallocation(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """Recommend budget shifts away from underperformers toward top-performing segments."""
    current_allocation = df.groupby("Audience Segment")["Spend ($)"].sum().reset_index().sort_values("Spend ($)", ascending=False)
    performance = df.groupby("Audience Segment")["Conversions"].sum().reset_index()
    performance = performance.merge(current_allocation, on="Audience Segment")
    performance["Efficiency"] = performance["Conversions"] / performance["Spend ($)"].replace(0, 1)

    top_segments = performance.sort_values("Efficiency", ascending=False).head(3)["Audience Segment"].tolist()
    underperformers = get_underperformers(df)["Audience Segment"].unique().tolist()

    recommended = current_allocation.copy()
    recommended["Recommended Spend ($)"] = recommended["Spend ($)"].astype(float)

    for idx, row in recommended.iterrows():
        if row["Audience Segment"] in underperformers:
            recommended.loc[idx, "Recommended Spend ($)"] *= 0.8

    budget_shift = current_allocation.loc[current_allocation["Audience Segment"].isin(underperformers), "Spend ($)"].sum() * 0.2
    if top_segments:
        top_share = budget_shift / len(top_segments)
        for segment in top_segments:
            recommended.loc[recommended["Audience Segment"] == segment, "Recommended Spend ($)"] += top_share

    recommended["Recommended Spend ($)"] = recommended["Recommended Spend ($)"].round(2)
    projected_conversion_change = budget_shift * 0.12
    return current_allocation, recommended, projected_conversion_change
