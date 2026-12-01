import os
import pandas as pd
import numpy as np

from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib


# ============================================================
# CONFIGURATION
# ============================================================

FEATURES_PATH = "data/user_features.csv"
ANSWERS_PATH = "dataset/answers/insiders.csv"

MODEL_DIR = "models"
RESULT_DIR = "results"

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)


print("=" * 60)
print("INSIDER THREAT DETECTION - MODEL TRAINING")
print("=" * 60)


# ============================================================
# 1. LOAD FEATURE DATA
# ============================================================

print("\n[1/6] Loading feature data...")

features = pd.read_csv(FEATURES_PATH)

print(f"Users loaded: {len(features)}")
print(f"Columns: {list(features.columns)}")


# ============================================================
# 2. PREPARE FEATURES
# ============================================================

print("\n[2/6] Preparing ML features...")

# User ID is not an ML feature
feature_columns = [
    "total_logins",
    "after_hours_logins",
    "unique_login_pcs",
    "total_logoffs",
    "total_device_events",
    "unique_device_pcs",
    "device_connects",
    "device_disconnects",
    "http_requests",
    "after_hours_http",
    "unique_http_pcs",
    "unique_urls",
    "unique_domains"
]

# Make sure the required columns exist
missing_columns = [
    col for col in feature_columns
    if col not in features.columns
]

if missing_columns:
    print("ERROR: Missing columns:")
    print(missing_columns)
    raise SystemExit


X = features[feature_columns].copy()

# Replace missing/infinite values
X = X.replace([np.inf, -np.inf], np.nan)
X = X.fillna(0)

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Save scaler
joblib.dump(
    scaler,
    os.path.join(MODEL_DIR, "scaler.pkl")
)

print(f"ML features: {len(feature_columns)}")
print("Feature scaling completed.")


# ============================================================
# 3. ISOLATION FOREST
# ============================================================

print("\n[3/6] Training Isolation Forest...")

isolation_forest = IsolationForest(
    n_estimators=200,
    contamination=0.05,
    random_state=42,
    n_jobs=-1
)

isolation_forest.fit(X_scaled)

# Isolation Forest:
# -1 = anomaly
#  1 = normal

isolation_prediction = isolation_forest.predict(X_scaled)

features["isolation_prediction"] = isolation_prediction

features["isolation_anomaly"] = (
    isolation_prediction == -1
).astype(int)

# Anomaly score
features["anomaly_score"] = (
    -isolation_forest.score_samples(X_scaled)
)

joblib.dump(
    isolation_forest,
    os.path.join(MODEL_DIR, "isolation_forest.pkl")
)

print(
    "Anomalies detected:",
    features["isolation_anomaly"].sum()
)


# ============================================================
# 4. K-MEANS CLUSTERING
# ============================================================

print("\n[4/6] Training K-Means...")

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)

features["cluster"] = kmeans.fit_predict(X_scaled)

joblib.dump(
    kmeans,
    os.path.join(MODEL_DIR, "kmeans.pkl")
)

print("Clusters created: 3")

print("\nUsers per cluster:")
print(features["cluster"].value_counts().sort_index())


# ============================================================
# 5. RANDOM FOREST
# ============================================================

print("\n[5/6] Preparing labels for supervised learning...")

# ============================================================
# R1 DOES NOT HAVE A DIRECT INSIDER ANSWER KEY
# Use Isolation Forest anomaly results as pseudo-labels.
# 0 = Normal user
# 1 = Anomalous / potential insider user
# ============================================================

features["insider_label"] = features["isolation_anomaly"].astype(int)

print("\nR1 labels:")
print(
    features["insider_label"]
    .value_counts()
    .rename({
        0: "Normal users",
        1: "Anomalous / Potential Insider users"
    })
)

# Prepare supervised learning data
X_rf = features[feature_columns].copy()
X_rf = X_rf.replace([np.inf, -np.inf], np.nan)
X_rf = X_rf.fillna(0)

X_rf = scaler.transform(X_rf)

y = features["insider_label"]


# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X_rf,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


print("\nTraining Random Forest...")

random_forest = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

random_forest.fit(X_train, y_train)

# Predictions
y_pred = random_forest.predict(X_test)

# Probability of insider threat
y_probability = random_forest.predict_proba(X_rf)[:, 1]

features["random_forest_probability"] = y_probability

features["random_forest_prediction"] = (
    y_probability >= 0.50
).astype(int)


# Save model
joblib.dump(
    random_forest,
    os.path.join(MODEL_DIR, "random_forest.pkl")
)


# ============================================================
# 6. EVALUATION
# ============================================================

print("\n[6/6] RANDOM FOREST RESULTS")
print("=" * 60)

accuracy = accuracy_score(y_test, y_pred)

print(f"\nAccuracy: {accuracy:.4f}")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Normal", "Insider"]
    )
)

print("\nConfusion Matrix:")
print(
    confusion_matrix(
        y_test,
        y_pred
    )
)


# ============================================================
# SAVE FINAL RESULTS
# ============================================================

print("\nSaving results...")

# Overall risk score
features["risk_score"] = (
    features["random_forest_probability"] * 0.5
    +
    features["isolation_anomaly"] * 0.3
    +
    (
        features["after_hours_logins"]
        /
        features["total_logins"].replace(0, 1)
    ).clip(0, 1) * 0.2
)

# Convert risk score to percentage
features["risk_score"] = (
    features["risk_score"] * 100
).round(2)


# Risk category
def risk_category(score):

    if score >= 70:
        return "HIGH"

    elif score >= 40:
        return "MEDIUM"

    else:
        return "LOW"


features["risk_category"] = (
    features["risk_score"]
    .apply(risk_category)
)


# Save complete results
OUTPUT_PATH = os.path.join(
    RESULT_DIR,
    "insider_threat_results.csv"
)

features.to_csv(
    OUTPUT_PATH,
    index=False
)


# ============================================================
# TOP SUSPICIOUS USERS
# ============================================================

print("\n" + "=" * 60)
print("TOP 20 SUSPICIOUS USERS")
print("=" * 60)

top_users = features.sort_values(
    "risk_score",
    ascending=False
)[
    [
        "user",
        "risk_score",
        "risk_category",
        "isolation_anomaly",
        "cluster",
        "random_forest_probability",
        "total_logins",
        "after_hours_logins",
        "http_requests"
    ]
].head(20)

print(
    top_users.to_string(index=False)
)


print("\n" + "=" * 60)
print("MODEL TRAINING COMPLETE")
print("=" * 60)

print("\nModels saved in:")
print(MODEL_DIR)

print("\nResults saved in:")
print(OUTPUT_PATH)