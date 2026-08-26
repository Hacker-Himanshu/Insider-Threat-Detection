import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Insider Threat Detection",
    page_icon="🛡️",
    layout="wide"
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_FILE = BASE_DIR / "results" / "insider_threat_results.csv"


# ============================================================
# TITLE
# ============================================================

st.title("🛡️ Insider Threat Detection System")
st.markdown(
    """
    ### AI-powered employee behavior monitoring

    This dashboard analyzes user activity using:

    - 🌲 Isolation Forest
    - 🔵 K-Means Clustering
    - 🌳 Random Forest
    - 📊 Behavioral risk analysis
    """
)

st.divider()


# ============================================================
# LOAD RESULTS
# ============================================================

if not RESULTS_FILE.exists():
    st.error(
        f"Results file not found:\n\n{RESULTS_FILE}\n\n"
        "Please run `python src/train_models.py` first."
    )
    st.stop()


@st.cache_data
def load_data():
    return pd.read_csv(RESULTS_FILE)


df = load_data()


# ============================================================
# CLEAN COLUMN NAMES
# ============================================================

df.columns = [str(col).strip() for col in df.columns]

# Display detected columns in sidebar
st.sidebar.header("⚙️ Dashboard")

st.sidebar.success(f"Loaded {len(df):,} users")

with st.sidebar.expander("Dataset Columns"):
    for column in df.columns:
        st.write(f"• {column}")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def find_column(possible_names):
    """
    Find a column using several possible names.
    """
    lower_columns = {
        str(col).lower(): col
        for col in df.columns
    }

    for name in possible_names:
        if name.lower() in lower_columns:
            return lower_columns[name.lower()]

    return None


user_col = find_column([
    "user",
    "username",
    "user_id"
])

risk_col = find_column([
    "risk_score",
    "risk",
    "score"
])

risk_level_col = find_column([
    "risk_level",
    "risk_category",
    "risk_class"
])

rf_probability_col = find_column([
    "random_forest_probability",
    "rf_probability",
    "probability"
])

rf_prediction_col = find_column([
    "random_forest_prediction",
    "rf_prediction"
])

anomaly_col = find_column([
    "isolation_anomaly",
    "anomaly",
    "anomaly_flag"
])

cluster_col = find_column([
    "cluster",
    "kmeans_cluster"
])

logins_col = find_column([
    "total_logins",
    "logins"
])

after_hours_col = find_column([
    "after_hours_logins",
    "after_hours"
])

http_col = find_column([
    "http_requests",
    "http"
])


# ============================================================
# CONVERT NUMERIC COLUMNS
# ============================================================

# ============================================================
# CONVERT NUMERIC COLUMNS
# ============================================================

for col in df.columns:
    if col not in [user_col, risk_level_col]:
        try:
            df[col] = pd.to_numeric(df[col])
        except (ValueError, TypeError):
            pass

# ============================================================
# CALCULATE HIGH RISK USERS
# ============================================================

if risk_level_col:
    high_risk_count = (
        df[risk_level_col]
        .astype(str)
        .str.upper()
        .eq("HIGH")
        .sum()
    )

    medium_risk_count = (
        df[risk_level_col]
        .astype(str)
        .str.upper()
        .eq("MEDIUM")
        .sum()
    )

    low_risk_count = (
        df[risk_level_col]
        .astype(str)
        .str.upper()
        .eq("LOW")
        .sum()
    )

else:
    high_risk_count = 0
    medium_risk_count = 0
    low_risk_count = len(df)


# ============================================================
# KPI CARDS
# ============================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "👥 Total Users",
        f"{len(df):,}"
    )

with col2:
    st.metric(
        "🚨 High Risk Users",
        f"{high_risk_count:,}"
    )

with col3:
    if anomaly_col:
        anomalies = pd.to_numeric(
            df[anomaly_col],
            errors="coerce"
        ).fillna(0)

        anomaly_count = int((anomalies == 1).sum())
    else:
        anomaly_count = 0

    st.metric(
        "⚠️ Anomalies",
        f"{anomaly_count:,}"
    )

with col4:
    if risk_col:
        avg_risk = pd.to_numeric(
            df[risk_col],
            errors="coerce"
        ).mean()

        st.metric(
            "📊 Average Risk Score",
            f"{avg_risk:.2f}"
        )
    else:
        st.metric(
            "📊 Average Risk Score",
            "N/A"
        )


st.divider()


# ============================================================
# RISK DISTRIBUTION
# ============================================================

st.header("📊 Risk Analysis")

chart_col1, chart_col2 = st.columns(2)


# ------------------------------------------------------------
# Risk level chart
# ------------------------------------------------------------

with chart_col1:

    if risk_level_col:

        risk_counts = (
            df[risk_level_col]
            .astype(str)
            .str.upper()
            .value_counts()
            .reset_index()
        )

        risk_counts.columns = [
            "Risk Level",
            "Users"
        ]

        fig = px.pie(
            risk_counts,
            names="Risk Level",
            values="Users",
            title="Risk Level Distribution",
            hole=0.4
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("Risk-level column not found.")


# ------------------------------------------------------------
# Cluster chart
# ------------------------------------------------------------

with chart_col2:

    if cluster_col:

        cluster_counts = (
            df[cluster_col]
            .value_counts()
            .sort_index()
            .reset_index()
        )

        cluster_counts.columns = [
            "Cluster",
            "Users"
        ]

        fig = px.bar(
            cluster_counts,
            x="Cluster",
            y="Users",
            title="K-Means User Clusters"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.info("Cluster column not found.")


# ============================================================
# RISK SCORE DISTRIBUTION
# ============================================================

if risk_col:

    st.subheader("📈 Risk Score Distribution")

    risk_data = pd.to_numeric(
        df[risk_col],
        errors="coerce"
    ).dropna()

    fig = px.histogram(
        risk_data,
        nbins=30,
        title="Distribution of User Risk Scores",
        labels={
            "value": "Risk Score"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# BEHAVIORAL ACTIVITY
# ============================================================

st.header("🔍 User Behavior Analysis")

behavior_columns = []

if logins_col:
    behavior_columns.append(logins_col)

if after_hours_col:
    behavior_columns.append(after_hours_col)

if http_col:
    behavior_columns.append(http_col)


if behavior_columns:

    selected_behavior = st.selectbox(
        "Select activity metric",
        behavior_columns
    )

    behavior_data = df[
        [user_col, selected_behavior]
    ].copy()

    behavior_data[selected_behavior] = pd.to_numeric(
        behavior_data[selected_behavior],
        errors="coerce"
    )

    behavior_data = (
        behavior_data
        .sort_values(
            selected_behavior,
            ascending=False
        )
        .head(20)
    )

    fig = px.bar(
        behavior_data,
        x=selected_behavior,
        y=user_col,
        orientation="h",
        title=f"Top Users by {selected_behavior}"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

else:
    st.info("No behavioral activity columns detected.")


# ============================================================
# HIGH RISK USERS
# ============================================================

st.header("🚨 High-Risk Users")

if risk_level_col:

    high_risk_df = df[
        df[risk_level_col]
        .astype(str)
        .str.upper()
        == "HIGH"
    ].copy()

    if not high_risk_df.empty:

        if risk_col:
            high_risk_df = high_risk_df.sort_values(
                risk_col,
                ascending=False
            )

        st.dataframe(
            high_risk_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "No high-risk users detected."
        )

else:

    st.info(
        "Risk-level information is not available."
    )


# ============================================================
# USER SEARCH
# ============================================================

st.header("🔎 Search User")

if user_col:

    search_user = st.text_input(
        "Enter username"
    )

    if search_user:

        user_result = df[
            df[user_col]
            .astype(str)
            .str.contains(
                search_user,
                case=False,
                na=False
            )
        ]

        if not user_result.empty:

            st.success(
                f"Found {len(user_result)} matching user(s)."
            )

            st.dataframe(
                user_result,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No matching user found."
            )


# ============================================================
# RANDOM FOREST RESULTS
# ============================================================

st.header("🌳 Random Forest Analysis")

rf_col1, rf_col2 = st.columns(2)

with rf_col1:

    if rf_probability_col:

        probability = pd.to_numeric(
            df[rf_probability_col],
            errors="coerce"
        )

        st.metric(
            "Average Insider Probability",
            f"{probability.mean():.2%}"
        )

with rf_col2:

    if rf_prediction_col:

        predictions = pd.to_numeric(
            df[rf_prediction_col],
            errors="coerce"
        )

        predicted_insiders = int(
            (predictions == 1).sum()
        )

        st.metric(
            "Predicted Insider Users",
            f"{predicted_insiders:,}"
        )


# ============================================================
# DATASET PREVIEW
# ============================================================

with st.expander("📋 View Complete Results Dataset"):

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# DOWNLOAD RESULTS
# ============================================================

st.header("📥 Export Results")

csv_data = df.to_csv(index=False)

st.download_button(
    label="Download Threat Analysis CSV",
    data=csv_data,
    file_name="insider_threat_analysis.csv",
    mime="text/csv"
)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Insider Threat Detection System | "
    "Machine Learning Project | "
    "Isolation Forest + K-Means + Random Forest"
)