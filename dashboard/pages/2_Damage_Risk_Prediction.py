from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import joblib
import json

# --------------------------------------------------
# 1. Load dashboard assets
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

PRIMARY = "#3478B8"
NAVY = "#102A43"

@st.cache_resource
def load_model():
    model = joblib.load(
        BASE_DIR / "models" / "rf_model.joblib"
    )

    encoder = joblib.load(
        BASE_DIR / "models" / "rf_encoder.joblib"
    )

    return model, encoder


@st.cache_data
def load_analytics():

    comparison = pd.read_csv(
        BASE_DIR / "data" / "model_comparison.csv"
    )

    importance = pd.read_csv(
        BASE_DIR / "data" / "feature_importance.csv"
    )

    historical_data = pd.read_csv(
        BASE_DIR / "data" / "wildlife_cleaned.csv"
    )

    with open(BASE_DIR / "data" / "metadata.json") as f:
        metadata = json.load(f)

    return comparison, importance, historical_data, metadata


model, encoder = load_model()

comparison, importance, historical_data, metadata = (
    load_analytics()
)

predictors = metadata["predictors"]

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
        02 / PREDICTIVE ANALYTICS
    </div>

    <div style="
        color: #FFFFFF;
        font-size: 34px;
        font-weight: 750;
        letter-spacing: -1px;
        margin-bottom: 8px;
    ">
        Damage Risk Prediction
    </div>

    <div style="
        color: #D6E3F0;
        font-size: 15px;
        line-height: 1.6;
    ">
        Estimate the probability of aircraft damage
        conditional on a reported wildlife strike
        using wildlife and operational characteristics.
    </div>

    <div style="
        color: #A6C8E8;
        font-size: 12px;
        margin-top: 20px;
    ">
        Selected Model: Random Forest Regressor
        | 9 Predictor Inputs
    </div>
</div>
""")

# --------------------------------------------------
# 4. Interactive prediction form
# --------------------------------------------------

st.subheader("Interactive Damage Risk Estimator")

st.markdown(
    "Select the characteristics of a wildlife strike "
    "to estimate its conditional damage probability."
)

predictor_labels = {
    "ac_mass": "Aircraft Mass Category",
    "stratum": "Wildlife Group",
    "size": "Wildlife Size",
    "animals_struck": "Number of Animals Struck",
    "height_bucket": "Flight Height",
    "time_of_day": "Time of Day",
    "speed_band_kt": "Aircraft Speed Band",
    "phase_of_flight": "Flight Phase",
    "decade": "Historical Period"
}

# Use categories learned by the fitted encoder
category_options = {
    predictor: categories.tolist()
    for predictor, categories in zip(
        predictors,
        encoder.categories_
    )
}

with st.form("damage_prediction_form"):

    input_values = {}

    cols = st.columns(3)

    for i, predictor in enumerate(predictors):

        with cols[i % 3]:

            input_values[predictor] = st.selectbox(
                predictor_labels.get(
                    predictor, predictor
                ),
                options=category_options[predictor],
                key=f"prediction_{predictor}"
            )

    submitted = st.form_submit_button(
    "Estimate Damage Probability",
    type="primary",
    width="stretch"
)

# --------------------------------------------------
# 5. Generate prediction and visualize results
# --------------------------------------------------

if submitted:

    # Preserve original predictor order
    input_df = pd.DataFrame(
        [input_values],
        columns=predictors
    )

    # Apply fitted encoder
    encoded_input = encoder.transform(input_df)

    # Generate damage probability
    probability = float(
        model.predict(encoded_input)[0]
    )

    probability_pct = probability * 100

    st.subheader("Prediction Result")

    # Semantic result styling
    st.html("""
    <style>
    .st-key-prediction_damage [data-testid="stMetric"] {
        border-top-color: #D97706;
    }

    .st-key-prediction_nondamage [data-testid="stMetric"] {
        border-top-color: #0D9488;
    }
    </style>
    """)

    gauge_col, result_col = st.columns([1.2, 1])

    # Probability gauge
    with gauge_col:

        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=probability_pct,

                number=dict(
                    suffix="%",
                    valueformat=".2f",
                    font=dict(
                        size=44,
                        color=NAVY
                    )
                ),

                title=dict(
                    text="Estimated Damage Probability",
                    font=dict(
                        size=16,
                        color=NAVY
                    )
                ),

                gauge=dict(
                    axis=dict(
                        range=[0, 100],
                        tickvals=[0, 25, 50, 75, 100],
                        ticksuffix="%",
                        tickfont=dict(
                            color="#526779",
                            size=11
                        )
                    ),

                    bar=dict(
                        color="#D97706",
                        thickness=0.7
                    ),

                    bgcolor="#E5EBF1",
                    borderwidth=0
                )
            )
        )

        gauge.update_layout(
            height=300,
            margin=dict(
                l=35,
                r=35,
                t=65,
                b=25
            ),
            paper_bgcolor="#FFFFFF",
            font=dict(
                family="Arial, sans-serif",
                color=NAVY
            )
        )

        st.plotly_chart(
            gauge,
            width="stretch",
            theme=None,
            config={"displayModeBar": False}
        )

    # Numerical probability results
    with result_col:

        with st.container(key="prediction_damage"):

            st.metric(
                "Estimated Damage Probability",
                f"{probability_pct:.2f}%",
                border=True
            )

        with st.container(key="prediction_nondamage"):

            st.metric(
                "Estimated Non-Damage Probability",
                f"{100 - probability_pct:.2f}%",
                border=True
            )

    st.markdown(
        f"For the selected characteristics, the model "
        f"estimates a **{probability_pct:.2f}% probability "
        f"of aircraft damage**, conditional on a "
        f"wildlife strike being reported."
    )

    # Historical combination validation
    matching = historical_data.copy()

    for predictor, value in input_values.items():

        matching = matching[
            matching[predictor].astype(str)
            == str(value)
        ]

    if matching.empty:

        st.warning(
            "This exact combination of characteristics "
            "was not observed in the historical dataset. "
            "Interpret the prediction cautiously."
        )

    else:

        historical_count = matching["strikes"].sum()

        st.caption(
            f"Matching historical reported strikes: "
            f"{historical_count:,.0f}. "
            "This count is for context, not an "
            "independent validation of the prediction."
        )

    with st.expander("View Selected Characteristics"):

        selected_inputs = pd.DataFrame({
            "Predictor": [
                predictor_labels.get(p, p)
                for p in predictors
            ],
            "Selected Value": [
                str(input_values[p])
                for p in predictors
            ]
        })

        st.dataframe(
            selected_inputs,
            hide_index=True,
            width="stretch"
        )

else:

    st.info(
        "Select the strike characteristics above and "
        "click Estimate Damage Probability to generate "
        "a prediction."
    )

st.divider()

# --------------------------------------------------
# Model performance evidence
# --------------------------------------------------

st.subheader("Model Performance")

st.caption(
    "Evaluation results from the held-out testing "
    "dataset used for model selection."
)

st.success(
    "Random Forest Regressor — Selected Model"
)

performance = comparison.copy()

rf_results = performance[
    performance["Model"]
    .astype(str)
    .str.contains("Random Forest", case=False)
].iloc[0]

m1, m2, m3 = st.columns(3)

m1.metric(
    "Weighted MAE",
    f"{rf_results['Weighted MAE']:.4f}",
    border=True
)

m2.metric(
    "Weighted RMSE",
    f"{rf_results['Weighted RMSE']:.4f}",
    border=True
)

m3.metric(
    "Binomial Log Loss",
    f"{rf_results['Binomial Log Loss']:.4f}",
    border=True
)

st.markdown(
    "The Random Forest Regressor achieved lower "
    "weighted MAE, weighted RMSE, and binomial "
    "log loss than the baseline Binomial GLM."
)

with st.expander(
    "View Detailed Model Comparison",
    expanded=False
):

    st.dataframe(
        comparison,
        hide_index=True,
        width="stretch"
    )

    st.caption(
        "Lower evaluation metrics indicate "
        "better predictive performance."
    )

st.divider()

# --------------------------------------------------
# 6. Predictor importance
# --------------------------------------------------

st.subheader("Model Interpretation")

st.markdown(
    "Aggregated feature importance indicates the "
    "relative contribution of each original predictor "
    "to the Random Forest model."
)

plot_data = importance.copy()

plot_data["Predictor Label"] = (
    plot_data["Predictor"]
    .map(predictor_labels)
    .fillna(plot_data["Predictor"])
)

plot_data = plot_data.sort_values(
    "Importance (%)",
    ascending=True
)

fig = px.bar(
    plot_data,
    x="Importance (%)",
    y="Predictor Label",
    orientation="h",
    text_auto=".2f",
    color_discrete_sequence=[PRIMARY],
    labels={
        "Importance (%)": "Relative Importance (%)",
        "Predictor Label": "Predictor"
    }
)

fig.update_traces(
    texttemplate="%{x:.2f}%",
    textposition="outside",
    cliponaxis=False
)

# Highlight the two most influential predictors
top_predictors = (
    plot_data.nlargest(2, "Importance (%)")
    ["Predictor Label"]
    .tolist()
)

bar_colors = [
    "#3478B8" if label in top_predictors
    else "#A9BED2"
    for label in plot_data["Predictor Label"]
]

fig.update_traces(
    marker_color=bar_colors
)

fig.update_layout(
    template="plotly_white",
    height=480,
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#FFFFFF",
    font=dict(
        family="Arial, sans-serif",
        color=NAVY,
        size=12
    ),
    margin=dict(
        l=20,
        r=60,
        t=20,
        b=30
    ),
    showlegend=False,
    bargap=0.30
)

fig.update_xaxes(
    ticksuffix="%",
    range=[
        0,
        plot_data["Importance (%)"].max() * 1.2
    ]
)

st.plotly_chart(
    fig,
    width="stretch",
    theme=None
)

# --------------------------------------------------
# 7. Business interpretation
# --------------------------------------------------

st.subheader("Key Predictive Insights")

st.markdown(
    """
- Wildlife size is the most influential predictor,
  accounting for approximately 43.41% of total
  aggregated feature importance.

- Wildlife size and wildlife group collectively
  account for approximately 57.31% of total importance.

- Aircraft mass and flight height also contribute
  to the model's damage probability estimates.
"""
)

st.markdown(
    "**Business Implication:** Wildlife characteristics "
    "and operational conditions should be considered "
    "when assessing potential aircraft damage risk "
    "and developing preventive strategies."
)

st.info(
    "Feature importance indicates predictive relevance, "
    "not causal effects or the direction of an association. "
    "Predictions are not airport-specific and do not "
    "estimate the probability of a strike occurring."
)

st.caption(
    "Source: FAA Wildlife Strike Data | Predictive Analytics"
)
