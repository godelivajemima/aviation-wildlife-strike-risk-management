from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json

# --------------------------------------------------
# 1. Load prescriptive analytics assets
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

PRIMARY = "#3478B8"
NAVY = "#102A43"
SECONDARY = "#B5C9DC"

@st.cache_data
def load_prescriptive_data():

    priority = pd.read_csv(
        BASE_DIR / "data" / "risk_priority.csv"
    )

    scenarios = pd.read_csv(
        BASE_DIR / "data" / "scenario_results.csv"
    )

    with open(BASE_DIR / "data" / "metadata.json") as f:
        metadata = json.load(f)

    return priority, scenarios, metadata


priority, scenarios, metadata = load_prescriptive_data()

target_groups = metadata["target_groups"]
baseline_total = metadata["baseline_total"]
baseline_target = metadata["baseline_target"]
total_strikes = metadata["prescriptive_total_strikes"]

target_share = baseline_target / baseline_total * 100

# --------------------------------------------------
# 2. Page header
# --------------------------------------------------

st.title("Mitigation Decision Support")

st.caption(
    "Prescriptive Analytics | "
    "Risk Prioritization and Scenario Simulation"
)

st.markdown(
    "Identify priority wildlife groups, explore "
    "recommended mitigation strategies, and evaluate "
    "potential reductions in expected damaging strikes."
)

st.info(
    "This page uses model predictions from the held-out "
    "testing dataset. Expected damaging strikes are "
    "model-based estimates, not observed damage counts "
    "or forecasts of future incidents."
)

# --------------------------------------------------
# 3. KPI cards
# --------------------------------------------------

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Reported Strikes — Test Set",
    f"{total_strikes:,.0f}",
    border=True
)

k2.metric(
    "Expected Damaging Strikes",
    f"{baseline_total:,.2f}",
    border=True
)

k3.metric(
    "Primary Mitigation Groups",
    len(target_groups),
    border=True
)

k4.metric(
    "Targeted Damage Burden",
    f"{target_share:.2f}%",
    border=True
)

st.divider()

# --------------------------------------------------
# 4. Wildlife risk prioritization
# --------------------------------------------------

st.subheader("Wildlife Mitigation Priorities")

st.markdown(
    "Wildlife groups are ranked according to their "
    "expected damaging strike burden, combining "
    "reported strike volume and predicted conditional "
    "damage probability."
)

plot_data = priority.sort_values(
    "expected_damaging_strikes",
    ascending=True
).copy()

plot_data["Priority Category"] = (
    plot_data["stratum"].apply(
        lambda group:
        "Primary Mitigation Group"
        if group in target_groups
        else "Other Wildlife Group"
    )
)

fig = px.bar(
    plot_data,
    x="expected_damaging_strikes",
    y="stratum",
    orientation="h",
    color="Priority Category",
    color_discrete_map={
        "Primary Mitigation Group": PRIMARY,
        "Other Wildlife Group": SECONDARY
    },
    text_auto=".1f",
    hover_data={
        "total_strikes": ":,.0f",
        "predicted_damage_rate_pct": ":.2f",
        "damage_burden_share_pct": ":.2f"
    },
    labels={
        "expected_damaging_strikes":
            "Expected Damaging Strikes",
        "stratum": "Wildlife Group",
        "total_strikes": "Reported Strikes",
        "predicted_damage_rate_pct":
            "Predicted Damage Rate (%)",
        "damage_burden_share_pct":
            "Damage Burden Share (%)"
    }
)

fig.update_yaxes(
    categoryorder="array",
    categoryarray=plot_data["stratum"].tolist()
)

fig.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig.update_layout(
    template="plotly_white",
    height=600,
    font=dict(color=NAVY, size=12),
    margin=dict(l=20, r=60, t=30, b=30),
    legend=dict(
        orientation="h",
        y=1.08,
        x=0,
        title_text=""
    )
)

fig.update_xaxes(
    range=[
        0,
        plot_data["expected_damaging_strikes"].max() * 1.2
    ]
)

st.plotly_chart(
    fig,
    width="stretch"
)

# Detailed ranking table

with st.expander("View Detailed Risk Priority Ranking"):

    ranking = priority.sort_values(
        "expected_damaging_strikes",
        ascending=False
    ).reset_index(drop=True)

    ranking = ranking[[
        "stratum",
        "total_strikes",
        "expected_damaging_strikes",
        "predicted_damage_rate_pct",
        "damage_burden_share_pct"
    ]].copy()

    ranking.insert(
        0,
        "Priority Rank",
        range(1, len(ranking) + 1)
    )

    ranking = ranking.rename(columns={
        "stratum": "Wildlife Group",
        "total_strikes": "Reported Strikes",
        "expected_damaging_strikes":
            "Expected Damaging Strikes",
        "predicted_damage_rate_pct":
            "Predicted Damage Rate (%)",
        "damage_burden_share_pct":
            "Damage Burden Share (%)"
    })

    st.dataframe(
        ranking.round(2),
        hide_index=True,
        width="stretch"
    )

st.markdown(
    f"The three primary mitigation groups collectively "
    f"account for **{target_share:.2f}%** of the "
    f"total expected damaging strike burden."
)

st.divider()

# --------------------------------------------------
# 5. Recommended mitigation strategies
# --------------------------------------------------

st.subheader("Recommended Mitigation Strategies")

strategies = pd.DataFrame([
    {
        "Wildlife Group": "Unidentified bird, medium",
        "Recommended Strategy":
            "Improve wildlife identification, monitoring, "
            "reporting quality, and general bird deterrence.",
        "Management Focus": "Primary mitigation"
    },
    {
        "Wildlife Group": "Waterfowl",
        "Recommended Strategy":
            "Manage standing water, drainage, and "
            "habitat attractiveness.",
        "Management Focus": "Primary mitigation"
    },
    {
        "Wildlife Group": "Raptors",
        "Recommended Strategy":
            "Manage prey availability, perching locations, "
            "and wildlife monitoring.",
        "Management Focus": "Primary mitigation"
    },
    {
        "Wildlife Group": "Deer",
        "Recommended Strategy":
            "Maintain perimeter fencing, conduct inspections, "
            "and strengthen runway surveillance.",
        "Management Focus": "Preventive control"
    }
])

st.dataframe(
    strategies,
    hide_index=True,
    width="stretch",
    column_config={
        "Recommended Strategy":
            st.column_config.TextColumn(
                "Recommended Strategy",
                width="large"
            )
    }
)

st.caption(
    "Deer remains a preventive control priority because "
    "of its high predicted conditional damage probability, "
    "despite its lower expected damage burden."
)

st.divider()

# --------------------------------------------------
# 6. Interactive mitigation scenario
# --------------------------------------------------

st.subheader("Interactive Mitigation Scenario")

st.markdown(
    "Adjust the assumed strike reduction percentage "
    "for the three primary mitigation groups to "
    "evaluate its potential impact."
)

st.markdown(
    "**Targeted wildlife groups:** "
    + ", ".join(target_groups)
)

reduction_pct = st.slider(
    "Assumed Strike Reduction (%)",
    min_value=0,
    max_value=30,
    value=20,
    step=1,
    help=(
        "Hypothetical reduction in reported strike volume "
        "among the three primary mitigation groups."
    )
)

reduction_rate = reduction_pct / 100

expected_avoided = baseline_target * reduction_rate

remaining_expected = baseline_total - expected_avoided

overall_reduction = (
    expected_avoided / baseline_total * 100
)

s1, s2, s3 = st.columns(3)

s1.metric(
    "Expected Damaging Strikes Avoided",
    f"{expected_avoided:,.2f}",
    border=True
)

s2.metric(
    "Remaining Expected Damaging Strikes",
    f"{remaining_expected:,.2f}",
    border=True
)

s3.metric(
    "Overall Damage Burden Reduction",
    f"{overall_reduction:.2f}%",
    border=True
)

# Baseline versus mitigation comparison

fig_scenario = go.Figure()

fig_scenario.add_trace(
    go.Bar(
        x=["Baseline", "Mitigation Scenario"],
        y=[baseline_total, remaining_expected],
        marker_color=[SECONDARY, PRIMARY],
        text=[
            f"{baseline_total:,.2f}",
            f"{remaining_expected:,.2f}"
        ],
        textposition="outside",
        cliponaxis=False
    )
)

fig_scenario.update_layout(
    template="plotly_white",
    height=380,
    font=dict(color=NAVY, size=12),
    yaxis_title="Expected Damaging Strikes",
    yaxis_range=[0, baseline_total * 1.2],
    margin=dict(l=20, r=30, t=30, b=30),
    showlegend=False
)

st.plotly_chart(
    fig_scenario,
    width="stretch"
)

st.markdown(
    f"Under the assumed **{reduction_pct}% reduction** "
    f"in reported strike volume among the targeted groups, "
    f"approximately **{expected_avoided:,.2f} expected "
    f"damaging strikes** could be avoided, equivalent "
    f"to a **{overall_reduction:.2f}% reduction** in "
    f"the overall expected damage burden."
)

# --------------------------------------------------
# 7. Reference scenarios
# --------------------------------------------------

st.subheader("Reference Mitigation Scenarios")

st.markdown(
    "The following scenarios correspond to the "
    "conservative, moderate, and optimistic assumptions "
    "evaluated in the analytical notebook."
)

st.dataframe(
    scenarios.round(2),
    hide_index=True,
    width="stretch"
)

fig_reference = px.bar(
    scenarios,
    x="Scenario",
    y="Expected Damaging Strikes Avoided",
    text_auto=".2f",
    color_discrete_sequence=[PRIMARY],
    category_orders={
        "Scenario": [
            "Conservative",
            "Moderate",
            "Optimistic"
        ]
    },
    hover_data=[
        "Assumed Strike Reduction (%)",
        "Overall Damage Burden Reduction (%)"
    ]
)

fig_reference.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig_reference.update_layout(
    template="plotly_white",
    height=380,
    font=dict(color=NAVY, size=12),
    margin=dict(l=20, r=30, t=30, b=30),
    showlegend=False
)

fig_reference.update_yaxes(
    range=[
        0,
        scenarios[
            "Expected Damaging Strikes Avoided"
        ].max() * 1.2
    ]
)

st.plotly_chart(
    fig_reference,
    width="stretch"
)

st.divider()

# --------------------------------------------------
# 8. Assumptions and business implications
# --------------------------------------------------

st.subheader("Scenario Assumptions and Limitations")

st.markdown(
    """
- The same assumed strike reduction percentage is
  applied to all three primary mitigation groups.

- Conditional damage probabilities remain unchanged.

- Reported strike volumes among non-targeted
  wildlife groups remain unchanged.

- Mitigation effectiveness is hypothetical and
  has not been empirically validated.

- Estimates apply to the historical testing sample,
  not to future strike volumes or individual airports.
"""
)

st.subheader("Management Recommendation")

st.markdown(
    "Prioritize mitigation resources toward medium-sized "
    "unidentified birds, waterfowl, and raptors while "
    "maintaining preventive controls for high-damage-risk "
    "wildlife such as deer."
)

st.markdown(
    "The moderate 20% strike reduction scenario may "
    "serve as an illustrative planning benchmark. "
    "Actual implementation should consider local "
    "conditions, operational feasibility, costs, "
    "and validated intervention effectiveness."
)

st.caption(
    "Source: FAA Wildlife Strike Data | Prescriptive Analytics"
)
