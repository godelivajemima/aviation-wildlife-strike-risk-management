from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Load dataset

BASE_DIR = Path(__file__).resolve().parents[1]

@st.cache_data
def load_data():
    return pd.read_csv(
        BASE_DIR / "data" / "wildlife_cleaned.csv"
    )

df = load_data()

PRIMARY = "#3478B8"
NAVY = "#102A43"

# 2. Page header

st.title("Wildlife Strike Overview")

st.caption(
    "Descriptive Analytics | Historical Wildlife Strike Patterns"
)

st.markdown(
    "Explore reported wildlife strikes and aircraft damage "
    "patterns across wildlife groups, flight operations, "
    "aircraft characteristics, and historical periods."
)

st.divider()

# 3. Interactive filters

st.sidebar.header("Data Filters")

filter_columns = {
    "decade": "Historical Period",
    "stratum": "Wildlife Group",
    "phase_of_flight": "Flight Phase",
    "mass_class": "Aircraft Mass Class"
}

filtered_df = df.copy()

for column, label in filter_columns.items():

    options = sorted(
        df[column].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options=options,
        default=[],
        placeholder="All",
        key=f"overview_{column}"
    )

    if selected:
        filtered_df = filtered_df[
            filtered_df[column].isin(selected)
        ]

if filtered_df.empty:
    st.warning(
        "No records match the selected filters. "
        "Please adjust your selection."
    )
    st.stop()

# 4. KPI cards

total_strikes = filtered_df["strikes"].sum()
damaging_strikes = filtered_df["damaging"].sum()
non_damaging_strikes = filtered_df["non_damaging"].sum()

damage_rate = (
    damaging_strikes / total_strikes * 100
    if total_strikes > 0 else 0
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Reported Strikes",
    f"{total_strikes:,.0f}",
    border=True
)

k2.metric(
    "Damaging Strikes",
    f"{damaging_strikes:,.0f}",
    border=True
)

k3.metric(
    "Non-Damaging Strikes",
    f"{non_damaging_strikes:,.0f}",
    border=True
)

k4.metric(
    "Observed Damage Rate",
    f"{damage_rate:.2f}%",
    border=True
)

st.caption(
    "Damage rate represents damaging strikes divided "
    "by total reported strikes within the selected data."
)

st.divider()

# 5. Aggregation and chart styling

def summarize_by(column):

    summary = filtered_df.groupby(
        column, as_index=False
    ).agg(
        total_strikes=("strikes", "sum"),
        damaging_strikes=("damaging", "sum")
    )

    summary["damage_rate"] = (
        summary["damaging_strikes"]
        / summary["total_strikes"] * 100
    )

    return summary


def style_chart(fig, height=420):

    fig.update_layout(
        template="plotly_white",
        height=height,
        font=dict(color=NAVY, size=12),
        margin=dict(l=20, r=30, t=30, b=30),
        showlegend=False,
        hoverlabel=dict(bgcolor="white")
    )

    return fig

# 6. Historical strike patterns

st.subheader("Historical Strike Patterns")

historical = summarize_by("decade").sort_values("decade")

col1, col2 = st.columns(2)

with col1:

    st.markdown("**Reported Strikes by Historical Period**")

    fig = px.bar(
        historical,
        x="decade",
        y="total_strikes",
        text_auto=",.0f",
        color_discrete_sequence=[PRIMARY],
        labels={
            "decade": "Historical Period",
            "total_strikes": "Reported Strikes"
        }
    )

    st.plotly_chart(
        style_chart(fig, 350),
        width="stretch"
    )

with col2:

    st.markdown("**Observed Damage Rate by Historical Period**")

    fig = px.bar(
        historical,
        x="decade",
        y="damage_rate",
        text_auto=".2f",
        color_discrete_sequence=[PRIMARY],
        labels={
            "decade": "Historical Period",
            "damage_rate": "Damage Rate (%)"
        }
    )

    fig.update_traces(texttemplate="%{y:.2f}%")
    fig.update_yaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(fig, 350),
        width="stretch"
    )

st.caption(
    "The 2020-2026 period is incomplete and should not "
    "be directly compared with complete decades in "
    "terms of strike volume."
)

st.divider()

# 7. Wildlife group analysis

st.subheader("Wildlife Group Analysis")

wildlife = summarize_by("stratum")

col1, col2 = st.columns(2)

with col1:

    st.markdown("**Reported Strikes by Wildlife Group**")

    plot_data = wildlife.sort_values("total_strikes")

    fig = px.bar(
        plot_data,
        x="total_strikes",
        y="stratum",
        orientation="h",
        color_discrete_sequence=[PRIMARY],
        labels={
            "total_strikes": "Reported Strikes",
            "stratum": "Wildlife Group"
        },
        hover_data=["damaging_strikes", "damage_rate"]
    )

    st.plotly_chart(
        style_chart(fig, 500),
        width="stretch"
    )

with col2:

    st.markdown("**Observed Damage Rate by Wildlife Group**")

    plot_data = wildlife.sort_values("damage_rate")

    fig = px.bar(
        plot_data,
        x="damage_rate",
        y="stratum",
        orientation="h",
        color_discrete_sequence=[PRIMARY],
        labels={
            "damage_rate": "Damage Rate (%)",
            "stratum": "Wildlife Group"
        },
        hover_data=["total_strikes", "damaging_strikes"]
    )

    fig.update_xaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(fig, 500),
        width="stretch"
    )

st.divider()

# --------------------------------------------------
# 8. Operational characteristics
# --------------------------------------------------

st.subheader("Operational Risk Characteristics")

phase = summarize_by("phase_of_flight")
aircraft = summarize_by("mass_class")

col1, col2 = st.columns(2)

with col1:

    st.markdown("**Observed Damage Rate by Flight Phase**")

    fig = px.bar(
        phase.sort_values("damage_rate"),
        x="damage_rate",
        y="phase_of_flight",
        orientation="h",
        color_discrete_sequence=[PRIMARY],
        labels={
            "damage_rate": "Damage Rate (%)",
            "phase_of_flight": "Flight Phase"
        },
        hover_data=["total_strikes", "damaging_strikes"]
    )

    fig.update_xaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

with col2:

    st.markdown("**Observed Damage Rate by Aircraft Mass**")

    fig = px.bar(
        aircraft,
        x="mass_class",
        y="damage_rate",
        text_auto=".2f",
        color_discrete_sequence=[PRIMARY],
        labels={
            "mass_class": "Aircraft Mass Class",
            "damage_rate": "Damage Rate (%)"
        },
        hover_data=["total_strikes", "damaging_strikes"]
    )

    fig.update_traces(texttemplate="%{y:.2f}%")
    fig.update_yaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

st.divider()

# 9. Dynamic analytical insights

st.subheader("Key Insights")

top_volume = wildlife.loc[
    wildlife["total_strikes"].idxmax()
]

top_damage = wildlife.loc[
    wildlife["damage_rate"].idxmax()
]

top_phase = phase.loc[
    phase["damage_rate"].idxmax()
]

st.markdown(
    f"""
- **Most frequently reported wildlife group:**
  {top_volume['stratum']} with
  {top_volume['total_strikes']:,.0f} reported strikes.

- **Highest observed wildlife damage rate:**
  {top_damage['stratum']} at
  {top_damage['damage_rate']:.2f}%
  ({top_damage['damaging_strikes']:,.0f} damaging strikes
  out of {top_damage['total_strikes']:,.0f} reported strikes).

- **Flight phase with the highest observed damage rate:**
  {top_phase['phase_of_flight']} at
  {top_phase['damage_rate']:.2f}%.
"""
)

st.markdown(
    "**Business Implication:** Wildlife management should "
    "consider both reported strike volume and conditional "
    "damage rates when identifying potential risk priorities."
)

st.info(
    "These results describe reported wildlife strikes. "
    "They are not exposure-adjusted strike incidence rates. "
    "Damage rates based on small strike counts should "
    "be interpreted cautiously."
)

st.caption(
    "Source: FAA Wildlife Strike Data | Descriptive Analytics"
)
