import pandas as pd
import numpy as np
from pathlib import Path
import joblib

from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from privacy import pseudonymize_user, get_privacy_key


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

FEATURES_PATH = BASE_DIR / "data" / "user_features_enhanced.csv"
MODEL_DIR = BASE_DIR / "models"
RESULT_DIR = BASE_DIR / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

OUTPUT_PATH = RESULT_DIR / "insider_threat_results.csv"


# ============================================================
# 2. FEATURE COLUMNS
# ============================================================

FEATURE_COLUMNS = [
    "total_logins",
    "after_hours_logins",
    "unique_login_pcs",
    "unique_login_days",
    "weekend_logins",
    "total_logoffs",
    "total_device_events",
    "unique_device_pcs",
    "unique_device_days",
    "device_connects",
    "device_disconnects",
    "http_requests",
    "after_hours_http",
    "unique_http_pcs",
    "unique_urls",
    "unique_domains",
    "unique_http_days",
    "after_hours_login_ratio",
    "after_hours_http_ratio",
    "logins_per_active_day",
    "http_requests_per_active_day",
    "http_requests_per_login",
    "device_events_per_login",
    "urls_per_100_requests",
    "domains_per_100_requests",
    "device_connect_disconnect_ratio"
]


print("=" * 65)
print("INSIDER THREAT DETECTION - MODEL TRAINING")
print("=" * 65)


# ============================================================
# 3. LOAD DATA
# ============================================================

print("\n[1/5] Loading enhanced features...")

features = pd.read_csv(FEATURES_PATH)

if "user" not in features.columns:
    raise ValueError("User identifier column is missing.")

missing = [
    col for col in FEATURE_COLUMNS
    if col not in features.columns
]

if missing:
    raise ValueError(f"Missing features: {missing}")

print("Users loaded:", len(features))
print("Features loaded:", len(FEATURE_COLUMNS))


# ============================================================
# 4. PREPARE FEATURES
# ============================================================

print("\n[2/5] Preparing features...")

X = features[FEATURE_COLUMNS].copy()

X = X.replace([np.inf, -np.inf], np.nan)
X = X.fillna(0)

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

joblib.dump(scaler, MODEL_DIR / "scaler.pkl")

print("Feature scaling completed.")


# ============================================================
# 5. ISOLATION FOREST
# ============================================================

print("\n[3/5] Training Isolation Forest...")

isolation_forest = IsolationForest(
    n_estimators=200,
    contamination=0.05,
    random_state=42,
    n_jobs=-1
)

isolation_forest.fit(X_scaled)

features["isolation_prediction"] = (
    isolation_forest.predict(X_scaled)
)

features["isolation_anomaly"] = (
    features["isolation_prediction"] == -1
).astype(int)

features["anomaly_score"] = (
    -isolation_forest.score_samples(X_scaled)
)

joblib.dump(
    isolation_forest,
    MODEL_DIR / "isolation_forest.pkl"
)

print(
    "Anomalies detected:",
    int(features["isolation_anomaly"].sum())
)


# ============================================================
# 6. K-MEANS CLUSTERING
# ============================================================

print("\n[4/5] Training K-Means...")

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

features["cluster"] = kmeans.fit_predict(X_scaled)

joblib.dump(kmeans, MODEL_DIR / "kmeans.pkl")

print("\nUsers per cluster:")
print(features["cluster"].value_counts().sort_index())


# ============================================================
# 7. CALCULATE EXPERIMENTAL RISK INDICATOR
# ============================================================

print("\n[5/5] Calculating risk indicators...")

# Convert anomaly scores into percentile scores.
features["anomaly_percentile"] = (
    features["anomaly_score"].rank(pct=True) * 100
)

# Combine anomaly score and after-hours login ratio.
features["risk_score"] = (
    features["anomaly_percentile"] * 0.70
    +
    features["after_hours_login_ratio"].clip(0, 1) * 30
).round(2)


def risk_category(score):

    if score >= 70:
        return "HIGH"

    elif score >= 40:
        return "MEDIUM"

    return "LOW"


features["risk_category"] = (
    features["risk_score"].apply(risk_category)
)


# ============================================================
# 8. PSEUDONYMIZE USER IDENTIFIERS
# ============================================================

key = get_privacy_key()


def normalize_user(value):

    value = str(value).strip()

    if "/" in value:
        value = value.split("/")[-1]

    return value.lower()


features["anonymous_user_id"] = (
    features["user"]
    .apply(normalize_user)
    .apply(lambda value: pseudonymize_user(value, key))
)


# ============================================================
# 9. SAVE RESULTS
# ============================================================

output_columns = [
    "anonymous_user_id"
] + FEATURE_COLUMNS + [
    "isolation_prediction",
    "isolation_anomaly",
    "anomaly_score",
    "anomaly_percentile",
    "cluster",
    "risk_score",
    "risk_category"
]

features[output_columns].to_csv(
    OUTPUT_PATH,
    index=False
)


# ============================================================
# 10. DISPLAY SUMMARY
# ============================================================

print("\n" + "=" * 65)
print("MODEL TRAINING SUMMARY")
print("=" * 65)

print("Users analyzed:", len(features))
print("Features used:", len(FEATURE_COLUMNS))
print("Anomalies detected:", int(features["isolation_anomaly"].sum()))

print("\nRisk category distribution:")
print(features["risk_category"].value_counts())

print("\nCluster distribution:")
print(features["cluster"].value_counts().sort_index())

print("\nTop 10 users requiring attention:")

print(
    features.sort_values(
        "risk_score",
        ascending=False
    )[
        [
            "anonymous_user_id",
            "risk_score",
            "risk_category",
            "isolation_anomaly",
            "cluster"
        ]
    ].head(10).to_string(index=False)
)

print("\nResults saved to:")
print(OUTPUT_PATH)

print("\nModels saved in:")
print(MODEL_DIR)

print("\nMODEL TRAINING COMPLETED")
print("=" * 65)