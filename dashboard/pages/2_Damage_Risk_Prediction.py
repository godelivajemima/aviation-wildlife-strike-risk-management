from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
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
# 2. Page header
# --------------------------------------------------

st.title("Damage Risk Prediction")

st.caption(
    "Predictive Analytics | Random Forest Regressor"
)

st.markdown(
    "Estimate the probability of aircraft damage "
    "conditional on a reported wildlife strike "
    "using wildlife and operational characteristics."
)

st.divider()

# --------------------------------------------------
# 3. Model performance
# --------------------------------------------------

st.subheader("Selected Predictive Model")

st.success(
    "Random Forest Regressor — Selected Model"
)

st.markdown(
    "The Random Forest Regressor was selected because "
    "it achieved lower weighted MAE, weighted RMSE, "
    "and binomial log loss than the baseline Binomial GLM."
)

st.dataframe(
    comparison,
    hide_index=True,
    width="stretch"
)

st.caption(
    "Model comparison is based on the held-out "
    "testing dataset used for model selection. "
    "Lower evaluation metrics indicate better performance."
)

st.divider()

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
# 5. Generate prediction
# --------------------------------------------------

if submitted:

    # Preserve original predictor order
    input_df = pd.DataFrame(
        [input_values],
        columns=predictors
    )

    # Apply the previously fitted encoder
    encoded_input = encoder.transform(input_df)

    # Generate predicted damage probability
    probability = float(
        model.predict(encoded_input)[0]
    )

    probability_pct = probability * 100

    st.subheader("Prediction Result")

    result_col1, result_col2 = st.columns(2)

    result_col1.metric(
        "Estimated Damage Probability",
        f"{probability_pct:.2f}%",
        border=True
    )

    result_col2.metric(
        "Estimated Non-Damage Probability",
        f"{100 - probability_pct:.2f}%",
        border=True
    )

    st.progress(probability)

    st.markdown(
        f"For the selected characteristics, the model "
        f"estimates a **{probability_pct:.2f}% probability "
        f"of aircraft damage**, conditional on a "
        f"wildlife strike being reported."
    )

    # Check whether the selected combination
    # exists in the historical dataset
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

fig.update_layout(
    template="plotly_white",
    height=480,
    font=dict(color=NAVY, size=12),
    margin=dict(l=20, r=60, t=20, b=30),
    showlegend=False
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
    width="stretch"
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
