import time

import plotly.express as px
import streamlit as st

from src.agent_logic import build_budget_reallocation, get_underperformers, simulate_agent_copy
from src.data_generation import load_marketing_data


def main():
    st.set_page_config(
        page_title="Agentic Campaign Optimization Engine",
        layout="wide",
        page_icon="📈",
    )

    st.title("Agentic Campaign Optimization Engine")
    st.markdown(
        "This workshop app demonstrates how an AI agent can analyze marketing performance, detect underperforming campaign segments, generate better ad copy, "
        "and recommend smarter budget moves."
    )

    df = load_marketing_data()
    underperformers = get_underperformers(df)

    st.sidebar.header("Workshop Navigation")
    page = st.sidebar.radio(
        "Choose a page",
        [
            "Campaign Dashboard",
            "Anomaly Detection",
            "Agentic Creative Optimization",
            "Budget Reallocation Engine",
        ],
    )

    if page == "Campaign Dashboard":
        st.header("Campaign Dashboard")
        st.markdown(
            "The agent monitors spend, conversions, and efficiency across platforms. This dashboard is the live view it uses to spot trends and risks."
        )

        summary_col1, summary_col2, summary_col3 = st.columns(3)
        summary_col1.metric("Total Campaigns", len(df))
        summary_col2.metric("Total Spend", f"${df['Spend ($)'].sum():,.0f}")
        summary_col3.metric("Average CTR", f"{df['CTR'].mean():.2%}")

        chart_col1, chart_col2 = st.columns((2, 1))
        with chart_col1:
            fig_spend_conv = px.scatter(
                df,
                x="Spend ($)",
                y="Conversions",
                color="Platform",
                hover_data=["Audience Segment", "CPA", "CTR"],
                title="Spend vs Conversions by Platform",
            )
            st.plotly_chart(fig_spend_conv, use_container_width=True)

        with chart_col2:
            cpa_by_platform = df.groupby("Platform")["CPA"].mean().reset_index()
            fig_cpa = px.bar(
                cpa_by_platform,
                x="Platform",
                y="CPA",
                color="Platform",
                title="Average CPA by Platform",
                text="CPA",
            )
            fig_cpa.update_traces(texttemplate="$%{text:.2f}", textposition="outside")
            st.plotly_chart(fig_cpa, use_container_width=True)

        with st.expander("Why this dashboard matters"):
            st.write(
                "A strong analytics dashboard helps the agent see both efficiency and scale. High spend with low conversions or rising CPA triggers optimization."
            )

    elif page == "Anomaly Detection":
        st.header("Anomaly Detection: Identifying Underperforming Segments")
        st.markdown(
            "The agent flags segments with unusually low engagement or high acquisition costs. These are the obvious candidates for creative refresh."
        )

        if not underperformers.empty:
            top_bad = underperformers.head(3)
            st.markdown("#### Top underperformers")
            for _, row in top_bad.iterrows():
                st.markdown(
                    f"- **{row['Audience Segment']}** on {row['Platform']}: CTR={row['CTR']:.2%}, CPA=${row['CPA']:.2f}, ROAS={row['ROAS']:.2f}"
                )

        metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
        metrics_col1.metric("Underperforming Rows", len(underperformers))
        metrics_col2.metric("Highest CPA", f"${underperformers['CPA'].max():.2f}")
        metrics_col3.metric("Lowest CTR", f"{underperformers['CTR'].min():.2%}")

        st.markdown("### Underperforming campaign rows")
        st.dataframe(underperformers.style.highlight_max(subset=["CPA"]).highlight_min(subset=["CTR"]))

        with st.expander("How the agent defines an underperformer"):
            st.write(
                "Any segment with CPA above $50 or CTR below 0.5% is flagged. The agent uses these thresholds to prioritize high-impact optimizations."
            )

    elif page == "Agentic Creative Optimization":
        st.header("Agentic Creative Optimization")
        st.markdown(
            "Choose one underperforming audience segment and run the AI agent to get a diagnosis and three new ad copy variants."
        )

        segment_options = underperformers["Audience Segment"].unique().tolist()
        selected_segment = st.selectbox("Select underperforming segment", segment_options)

        if st.button("Run AI Agent"):
            with st.spinner("Analyzing the segment and generating new ad copy..."):
                time.sleep(2)
                analysis, variants = simulate_agent_copy(selected_segment, df)
                st.success("Agent recommendations generated")
                st.markdown(f"**Agent analysis:** {analysis}")

                for idx, variant in enumerate(variants, start=1):
                    with st.container():
                        st.markdown(f"### Variant {idx}")
                        st.write(f"**Headline:** {variant['Headline']}")
                        st.write(f"**Primary Text:** {variant['Primary Text']}")

    elif page == "Budget Reallocation Engine":
        st.header("Budget Reallocation Engine")
        st.markdown(
            "The agent shifts budget away from poor performers and reallocates it to top performers, projecting stronger conversion outcomes."
        )

        current_alloc, recommended_alloc, projected_gain = build_budget_reallocation(df)
        alloc_comparison = current_alloc.merge(
            recommended_alloc[["Audience Segment", "Recommended Spend ($)"],],
            on="Audience Segment",
        ).rename(columns={"Spend ($)": "Current Spend ($)"})

        left, right = st.columns(2)
        with left:
            st.subheader("Current Budget Allocation")
            st.dataframe(alloc_comparison[["Audience Segment", "Current Spend ($)"].sort_values("Current Spend ($)", ascending=False).head(12)])
        with right:
            st.subheader("Recommended Allocation")
            st.dataframe(alloc_comparison[["Audience Segment", "Recommended Spend ($)"].sort_values("Recommended Spend ($)", ascending=False).head(12)])

        st.metric("Projected Conversion Increase", f"+{projected_gain:.0f} conversions", "based on the recommended shift")

        fig_budget = px.bar(
            alloc_comparison.melt(
                id_vars=["Audience Segment"],
                value_vars=["Current Spend ($)", "Recommended Spend ($)"],
                var_name="Allocation",
                value_name="Spend",
            ),
            x="Audience Segment",
            y="Spend",
            color="Allocation",
            barmode="group",
            title="Current vs Recommended Budget Allocation",
        )
        st.plotly_chart(fig_budget, use_container_width=True)

    st.sidebar.markdown("---")
    st.sidebar.markdown("Built for a workshop demo that explains the AI agent's decisions at each step.")


if __name__ == "__main__":
    main()
