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
# 2. Executive page header
# --------------------------------------------------

st.html("""
<div style="
    background: linear-gradient(110deg, #102A43, #214F77);
    border-radius: 14px;
    padding: 28px 32px;
    margin-bottom: 24px;
">
    <div style="
        color: #A6C8E8;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 10px;
    ">
        03 / PRESCRIPTIVE ANALYTICS
    </div>

    <div style="
        color: #FFFFFF;
        font-size: 34px;
        font-weight: 750;
        letter-spacing: -1px;
        margin-bottom: 8px;
    ">
        Mitigation Decision Support
    </div>

    <div style="
        color: #D6E3F0;
        font-size: 15px;
        line-height: 1.6;
    ">
        Prioritize wildlife mitigation resources,
        evaluate intervention strategies, and
        quantify potential reductions in expected
        damaging strikes.
    </div>

    <div style="
        color: #A6C8E8;
        font-size: 12px;
        margin-top: 20px;
    ">
        Model-Based Risk Prioritization
        | Interactive What-If Analysis
    </div>
</div>
""")

st.info(
    "This page uses model predictions from the held-out "
    "testing dataset. Expected damaging strikes are "
    "model-based estimates, not observed damage counts "
    "or forecasts of future incidents."
)

# --------------------------------------------------
# 3. Executive KPI cards
# --------------------------------------------------

st.html("""
<style>
.st-key-prescriptive_volume [data-testid="stMetric"] {
    border-top-color: #3478B8;
}

.st-key-prescriptive_damage [data-testid="stMetric"] {
    border-top-color: #D97706;
}

.st-key-prescriptive_groups [data-testid="stMetric"] {
    border-top-color: #3478B8;
}

.st-key-prescriptive_burden [data-testid="stMetric"] {
    border-top-color: #D97706;
}
</style>
""")

k1, k2, k3, k4 = st.columns(4)

with k1:
    with st.container(key="prescriptive_volume"):
        st.metric(
            "Reported Strikes — Test Set",
            f"{total_strikes:,.0f}",
            border=True
        )

with k2:
    with st.container(key="prescriptive_damage"):
        st.metric(
            "Expected Damaging Strikes",
            f"{baseline_total:,.2f}",
            border=True
        )

with k3:
    with st.container(key="prescriptive_groups"):
        st.metric(
            "Primary Mitigation Groups",
            len(target_groups),
            border=True
        )

with k4:
    with st.container(key="prescriptive_burden"):
        st.metric(
            "Targeted Damage Burden",
            f"{target_share:.2f}%",
            border=True
        )

st.caption(
    "Risk prioritization combines reported strike volume "
    "and predicted conditional damage probability."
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

# Highlight primary mitigation groups

primary_groups = (
    priority[
        priority["stratum"].isin(target_groups)
    ]
    .sort_values(
        "expected_damaging_strikes",
        ascending=False
    )
    .reset_index(drop=True)
)

priority_columns = st.columns(3)

for i, (_, group) in enumerate(primary_groups.iterrows()):

    with priority_columns[i]:

        with st.container(border=True):

            st.caption(f"PRIORITY {i + 1:02d}")

            st.markdown(
                f"#### {group['stratum']}"
            )

            st.metric(
                "Expected Damaging Strikes",
                f"{group['expected_damaging_strikes']:,.2f}"
            )

            st.markdown(
                f"**{group['damage_burden_share_pct']:.2f}%** "
                "of total expected damage burden"
            )

            st.progress(
                float(
                    group["damage_burden_share_pct"] / 100
                )
            )

            st.caption(
                f"Predicted damage probability: "
                f"{group['predicted_damage_rate_pct']:.2f}%"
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
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial, sans-serif",
        color=NAVY,
        size=12
    ),
    margin=dict(l=20, r=60, t=40, b=30),
    bargap=0.30,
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
    width="stretch",
    theme=None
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

strategy_columns = st.columns(2)

for i, (_, strategy) in enumerate(strategies.iterrows()):

    with strategy_columns[i % 2]:

        with st.container(border=True):

            st.caption(
                strategy["Management Focus"].upper()
            )

            st.markdown(
                f"#### {strategy['Wildlife Group']}"
            )

            st.markdown(
                strategy["Recommended Strategy"]
            )

st.caption(
    "Deer remains a preventive control priority because "
    "of its high predicted conditional damage probability, "
    "despite its lower expected damage burden."
)

st.divider()

# --------------------------------------------------
# 6. Interactive mitigation impact simulator
# --------------------------------------------------

st.subheader("Mitigation Impact Simulator")

st.caption(
    "Evaluate potential impact under hypothetical "
    "strike reduction assumptions."
)

st.html("""
<style>
.st-key-scenario_avoided [data-testid="stMetric"] {
    border-top-color: #0D9488;
}

.st-key-scenario_remaining [data-testid="stMetric"] {
    border-top-color: #3478B8;
}

.st-key-scenario_reduction [data-testid="stMetric"] {
    border-top-color: #0D9488;
}
</style>
""")

with st.container(border=True):

    st.markdown("#### Scenario Configuration")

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
            "Hypothetical reduction in reported strike "
            "volume among the three primary mitigation "
            "groups."
        )
    )

    st.caption(
        "Reference assumptions: Conservative 10% | "
        "Moderate 20% | Optimistic 30%"
    )

# Preserve original scenario calculations

reduction_rate = reduction_pct / 100

expected_avoided = baseline_target * reduction_rate

remaining_expected = baseline_total - expected_avoided

overall_reduction = (
    expected_avoided / baseline_total * 100
)

st.markdown("#### Estimated Scenario Impact")

s1, s2, s3 = st.columns(3)

with s1:
    with st.container(key="scenario_avoided"):
        st.metric(
            "Expected Damaging Strikes Avoided",
            f"{expected_avoided:,.2f}",
            border=True
        )

with s2:
    with st.container(key="scenario_remaining"):
        st.metric(
            "Remaining Expected Damaging Strikes",
            f"{remaining_expected:,.2f}",
            border=True
        )

with s3:
    with st.container(key="scenario_reduction"):
        st.metric(
            "Overall Damage Burden Reduction",
            f"{overall_reduction:.2f}%",
            border=True
        )

# Baseline versus scenario visualization

fig_scenario = go.Figure()

fig_scenario.add_trace(
    go.Bar(
        name="Remaining Expected Damage",
        y=["Baseline", "Mitigation Scenario"],
        x=[baseline_total, remaining_expected],
        orientation="h",
        marker_color=[SECONDARY, PRIMARY],
        text=[
            f"{baseline_total:,.2f}",
            f"{remaining_expected:,.2f}"
        ],
        textposition="inside",
        insidetextfont=dict(color=NAVY, size=13)
    )
)

fig_scenario.add_trace(
    go.Bar(
        name="Expected Damage Avoided",
        y=["Baseline", "Mitigation Scenario"],
        x=[0, expected_avoided],
        orientation="h",
        marker_color="#0D9488",
        text=[
            "",
            f"{expected_avoided:,.2f}"
            if expected_avoided > 0 else ""
        ],
        textposition="inside",
        insidetextfont=dict(
            color="#FFFFFF",
            size=13
        )
    )
)

fig_scenario.update_layout(
    template="plotly_white",
    barmode="stack",
    height=300,
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial, sans-serif",
        color=NAVY,
        size=12
    ),
    xaxis_title="Expected Damaging Strikes",
    xaxis_range=[0, baseline_total * 1.05],
    margin=dict(l=20, r=25, t=40, b=35),
    legend=dict(
        orientation="h",
        x=0,
        y=1.15
    ),
    bargap=0.45
)

fig_scenario.update_yaxes(
    categoryorder="array",
    categoryarray=[
        "Baseline",
        "Mitigation Scenario"
    ],
    autorange="reversed"
)

fig_scenario.update_xaxes(
    gridcolor="#E5EBF1",
    zeroline=False
)

st.plotly_chart(
    fig_scenario,
    width="stretch",
    theme=None
)

# Dynamic management impact statement

st.html(f"""
<div style="
    background-color: #FFFFFF;
    border: 1px solid #DCE4EC;
    border-left: 5px solid #0D9488;
    border-radius: 10px;
    padding: 24px;
    margin-top: 12px;
    margin-bottom: 24px;
">
    <div style="
        color: #0D9488;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 10px;
    ">
        ESTIMATED MITIGATION IMPACT
    </div>

    <div style="
        color: #102A43;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 10px;
    ">
        {overall_reduction:.2f}% potential reduction
        in expected damage burden
    </div>

    <div style="
        color: #526779;
        font-size: 14px;
        line-height: 1.7;
    ">
        Under an assumed {reduction_pct}% reduction
        in reported strikes among the targeted groups,
        approximately {expected_avoided:,.2f} expected
        damaging strikes could be avoided within the
        historical testing sample.
    </div>
</div>
""")

st.caption(
    "Illustrative scenario under stated assumptions. "
    "Not a forecast or a guaranteed intervention outcome."
)

st.divider()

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
    color_discrete_sequence=["#0D9488"],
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
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial, sans-serif",
        color=NAVY,
        size=12
    ),
    margin=dict(l=20, r=30, t=30, b=30),
    showlegend=False,
    bargap=0.40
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
    width="stretch",
    theme=None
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

st.html("""
<div style="
    background-color: #FFFFFF;
    border: 1px solid #DCE4EC;
    border-left: 5px solid #3478B8;
    border-radius: 12px;
    padding: 26px;
    margin-bottom: 20px;
">
    <div style="
        color: #3478B8;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 12px;
    ">
        STRATEGIC RESOURCE ALLOCATION
    </div>

    <div style="
        color: #102A43;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 12px;
    ">
        Prioritize expected damage burden while
        maintaining preventive controls.
    </div>

    <div style="
        color: #526779;
        font-size: 14px;
        line-height: 1.8;
    ">
        Direct primary mitigation resources toward
        medium-sized unidentified birds, waterfowl,
        and raptors. Maintain preventive measures
        for high-damage-risk wildlife such as deer.
        <br><br>
        The moderate 20% strike reduction scenario
        may serve as an illustrative planning benchmark.
        Actual implementation should consider local
        conditions, operational feasibility, costs,
        and validated intervention effectiveness.
    </div>
</div>
""")

st.caption(
    "Source: FAA Wildlife Strike Data | Prescriptive Analytics"
)
