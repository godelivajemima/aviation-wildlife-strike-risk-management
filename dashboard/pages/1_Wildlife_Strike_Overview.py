from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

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

# 2. Executive page header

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
        01 / DESCRIPTIVE ANALYTICS
    </div>

    <div style="
        color: #FFFFFF;
        font-size: 34px;
        font-weight: 750;
        letter-spacing: -1px;
        margin-bottom: 8px;
    ">
        Wildlife Strike Overview
    </div>

    <div style="
        color: #D6E3F0;
        font-size: 15px;
        line-height: 1.6;
    ">
        Explore historical wildlife strike patterns,
        aircraft damage severity, and operational risk
        characteristics.
    </div>

    <div style="
        color: #A6C8E8;
        font-size: 12px;
        margin-top: 20px;
    ">
        FAA Wildlife Strike Data | Historical Coverage: 1990–2026
    </div>
</div>
""")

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

# Semantic KPI styling
st.markdown("""
<style>
.st-key-overview_volume [data-testid="stMetric"] {
    border-top-color: #3478B8;
}

.st-key-overview_damage [data-testid="stMetric"] {
    border-top-color: #D97706;
}

.st-key-overview_nondamage [data-testid="stMetric"] {
    border-top-color: #0D9488;
}

.st-key-overview_rate [data-testid="stMetric"] {
    border-top-color: #D97706;
}
</style>
""", unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)

with k1:
    with st.container(key="overview_volume"):
        st.metric(
            "Reported Strikes",
            f"{total_strikes:,.0f}",
            border=True
        )

with k2:
    with st.container(key="overview_damage"):
        st.metric(
            "Damaging Strikes",
            f"{damaging_strikes:,.0f}",
            border=True
        )

with k3:
    with st.container(key="overview_nondamage"):
        st.metric(
            "Non-Damaging Strikes",
            f"{non_damaging_strikes:,.0f}",
            border=True
        )

with k4:
    with st.container(key="overview_rate"):
        st.metric(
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

    # Identify damage-rate charts
    x_title = fig.layout.xaxis.title.text or ""
    y_title = fig.layout.yaxis.title.text or ""

    is_damage_chart = (
        "Damage Rate" in x_title
        or "Damage Rate" in y_title
    )

    chart_color = (
        "#D97706" if is_damage_chart
        else "#3478B8"
    )

    fig.update_traces(
        marker_color=chart_color,
        marker_line_width=0,
        selector=dict(type="bar")
    )

    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial, sans-serif",
            color=NAVY,
            size=12
        ),
        margin=dict(
            l=20,
            r=30,
            t=25,
            b=35
        ),
        bargap=0.30,
        showlegend=False,
        hoverlabel=dict(
            bgcolor="#102A43",
            font_color="#FFFFFF"
        )
    )

    fig.update_xaxes(
        gridcolor="#E5EBF1",
        zeroline=False,
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#E5EBF1",
        zeroline=False,
        automargin=True
    )

    return fig


# 6. Historical strike patterns

st.subheader("Historical Strike Patterns")

st.markdown(
    "**Reported Strike Volume and Observed Damage Rate**"
)

historical = summarize_by("decade").sort_values("decade")

# Identify the incomplete historical period
period_labels = [
    period + "*" if period == "2020-2026" else period
    for period in historical["decade"]
]

bar_colors = [
    "#A6C8E8" if period == "2020-2026" else PRIMARY
    for period in historical["decade"]
]

# Create chart with two y-axes
fig = make_subplots(
    specs=[[{"secondary_y": True}]]
)

# Reported strike volume
fig.add_trace(
    go.Bar(
        x=period_labels,
        y=historical["total_strikes"],
        name="Reported Strikes",
        marker_color=bar_colors,
        text=[
            f"{value:,.0f}"
            for value in historical["total_strikes"]
        ],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="Reported strikes: %{y:,.0f}<extra></extra>"
    ),
    secondary_y=False
)

# Observed damage rate
fig.add_trace(
    go.Scatter(
        x=period_labels,
        y=historical["damage_rate"],
        name="Observed Damage Rate",
        mode="lines+markers+text",
        line=dict(
            color="#D97706",
            width=3
        ),
        marker=dict(
            size=10,
            color="#D97706",
            line=dict(color="white", width=1)
        ),
        text=[
            f"{value:.2f}%"
            for value in historical["damage_rate"]
        ],
        textposition="bottom center",
        textfont=dict(
            color="#A65C00",
            size=12
        ),
        hovertemplate="Damage rate: %{y:.2f}%<extra></extra>"
    ),
    secondary_y=True
)

# Chart layout
fig.update_layout(
    template="plotly_white",
    height=450,
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial, sans-serif",
        color=NAVY,
        size=12
    ),
    margin=dict(
        l=30,
        r=30,
        t=65,
        b=40
    ),
    bargap=0.45,
    hovermode="x unified",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.05,
        xanchor="center",
        x=0.5
    )
)

# Left y-axis: reported strikes
fig.update_yaxes(
    title_text="Reported Strikes",
    title_font_color=PRIMARY,
    tickfont_color=PRIMARY,
    tickformat="~s",
    range=[
        0,
        max(historical["total_strikes"].max() * 1.25, 1)
    ],
    gridcolor="#E5EBF1",
    zeroline=False,
    secondary_y=False
)

# Right y-axis: observed damage rate
fig.update_yaxes(
    title_text="Observed Damage Rate (%)",
    title_font_color="#D97706",
    tickfont_color="#D97706",
    ticksuffix="%",
    range=[
        0,
        max(historical["damage_rate"].max() * 1.25, 1)
    ],
    showgrid=False,
    zeroline=False,
    secondary_y=True
)

fig.update_xaxes(
    title_text="Historical Period",
    type="category",
    showgrid=False
)

st.plotly_chart(
    fig,
    width="stretch",
    theme=None
)

st.caption(
    "*2020-2026 represents a partial decade. "
    "Reported strike volumes for this period "
    "should not be directly compared with "
    "complete ten-year periods."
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
        width="stretch", theme=None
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
        width="stretch", theme=None
    )

st.divider()

# 8. Operational characteristics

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
        width="stretch", theme=None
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
        width="stretch", theme=None
    )

st.divider()

# 9. Executive analytical insights

st.subheader("Executive Insights")

st.caption(
    "Key findings dynamically generated from the "
    "currently selected historical records."
)

top_volume = wildlife.loc[
    wildlife["total_strikes"].idxmax()
]

top_damage = wildlife.loc[
    wildlife["damage_rate"].idxmax()
]

top_phase = phase.loc[
    phase["damage_rate"].idxmax()
]

insight1, insight2, insight3 = st.columns(3)

with insight1:
    with st.container(border=True):

        st.caption("STRIKE FREQUENCY")

        st.markdown(
            f"#### {top_volume['stratum']}"
        )

        st.markdown(
            f"**{top_volume['total_strikes']:,.0f} "
            f"reported strikes**"
        )

        st.caption(
            "Most frequently reported wildlife group "
            "within the selected data."
        )

with insight2:
    with st.container(border=True):

        st.caption("WILDLIFE DAMAGE RATE")

        st.markdown(
            f"#### {top_damage['stratum']}"
        )

        st.markdown(
            f"**{top_damage['damage_rate']:.2f}% "
            f"observed damage rate**"
        )

        st.caption(
            f"{top_damage['damaging_strikes']:,.0f} "
            f"damaging strikes out of "
            f"{top_damage['total_strikes']:,.0f} "
            f"reported strikes."
        )

with insight3:
    with st.container(border=True):

        st.caption("OPERATIONAL DAMAGE RATE")

        st.markdown(
            f"#### {top_phase['phase_of_flight']}"
        )

        st.markdown(
            f"**{top_phase['damage_rate']:.2f}% "
            f"observed damage rate**"
        )

        st.caption(
            f"{top_phase['damaging_strikes']:,.0f} "
            f"damaging strikes out of "
            f"{top_phase['total_strikes']:,.0f} "
            f"reported strikes."
        )

# Management implication
st.html("""
<div style="
    background-color: #FFFFFF;
    border: 1px solid #DCE4EC;
    border-left: 5px solid #3478B8;
    border-radius: 10px;
    padding: 24px;
    margin-top: 20px;
    margin-bottom: 20px;
">
    <div style="
        color: #3478B8;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 10px;
    ">
        MANAGEMENT IMPLICATION
    </div>

    <div style="
        color: #102A43;
        font-size: 18px;
        font-weight: 650;
        margin-bottom: 8px;
    ">
        Frequency and damage severity require
        different management priorities.
    </div>

    <div style="
        color: #526779;
        font-size: 14px;
        line-height: 1.6;
    ">
        Wildlife management should consider both reported
        strike volume and conditional damage rates when
        identifying potential risk priorities.
    </div>
</div>
""")

st.info(
    "These results describe reported wildlife strikes. "
    "They are not exposure-adjusted strike incidence rates. "
    "Damage rates based on small strike counts should "
    "be interpreted cautiously."
)

st.caption(
    "Source: FAA Wildlife Strike Data | Descriptive Analytics"
)
