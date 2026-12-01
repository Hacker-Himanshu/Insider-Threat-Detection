
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "user_profiles.csv"
OUTPUT_FILE = BASE_DIR / "results" / "activity_indicators.csv"

# Features evaluated by this detection system
NUMERIC_FEATURES = [
    "total_logins",
    "after_hours_logins",
    "total_device_events",
    "http_requests",
    "unique_urls",
    "unique_domains"
]

print("=" * 65)
print("INSIDER THREAT - ACTIVITY INDICATOR DETECTION")
print("=" * 65)

# 1. Load profiles
df = pd.read_csv(INPUT_FILE)

required = [
    "anonymous_user_id",
    "role",
    "reference_cohort"
] + NUMERIC_FEATURES

missing = [col for col in required if col not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

# 2. Convert numeric fields safely
for col in NUMERIC_FEATURES:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# 3. Interpret reference cohort
df["reference_cohort"] = (
    df["reference_cohort"]
    .astype(str)
    .str.lower()
    .isin(["true", "1", "yes"])
)

# 4. Calculate after-hours login ratio
df["after_hours_login_ratio"] = (
    df["after_hours_logins"]
    / df["total_logins"].replace(0, 1)
)

# 5. Reference users for baseline calculations
reference = df[df["reference_cohort"]].copy()

if reference.empty:
    raise ValueError("No reference users available.")

# 6. Calculate role-specific 95th percentile thresholds
# Use global reference baseline for roles with fewer than
# 10 reference users.

metrics = {
    "after_hours_login_ratio": "Unusual after-hours login pattern",
    "http_requests": "Excessive web activity",
    "unique_urls": "Unusual URL access volume",
    "unique_domains": "Unusual domain access volume",
    "total_device_events": "Unusual device activity"
}

global_thresholds = {}

for metric in metrics:
    global_thresholds[metric] = reference[metric].quantile(0.95)

def get_threshold(role, metric):
    role_reference = reference[reference["role"] == role]

    if len(role_reference) >= 10:
        return role_reference[metric].quantile(0.95)

    return global_thresholds[metric]

# 7. Detect indicators
df["unusual_login"] = False
df["excessive_web_activity"] = False
df["unusual_url_access"] = False
df["unusual_domain_access"] = False
df["unusual_device_activity"] = False

df["alert_reasons"] = ""

for index, row in df.iterrows():

    reasons = []

    # Unusual login pattern
    login_limit = get_threshold(
        row["role"], "after_hours_login_ratio"
    )

    if (
        row["total_logins"] >= 2
        and row["after_hours_logins"] >= 1
        and row["after_hours_login_ratio"] > login_limit
    ):
        df.at[index, "unusual_login"] = True
        reasons.append("Unusual after-hours login pattern")

    # Excessive HTTP requests
    http_limit = get_threshold(
        row["role"], "http_requests"
    )

    if row["http_requests"] > http_limit:
        df.at[index, "excessive_web_activity"] = True
        reasons.append("HTTP requests above baseline")

    # Unusual URL access volume
    url_limit = get_threshold(
        row["role"], "unique_urls"
    )

    if row["unique_urls"] > url_limit:
        df.at[index, "unusual_url_access"] = True
        reasons.append("Unique URL count above baseline")

    # Unusual domain access volume
    domain_limit = get_threshold(
        row["role"], "unique_domains"
    )

    if row["unique_domains"] > domain_limit:
        df.at[index, "unusual_domain_access"] = True
        reasons.append("Unique domain count above baseline")

    # Unusual device activity
    device_limit = get_threshold(
        row["role"], "total_device_events"
    )

    if row["total_device_events"] > device_limit:
        df.at[index, "unusual_device_activity"] = True
        reasons.append("Device events above baseline")

    df.at[index, "alert_reasons"] = "; ".join(reasons)

# 8. Calculate indicator count
indicator_columns = [
    "unusual_login",
    "excessive_web_activity",
    "unusual_url_access",
    "unusual_domain_access",
    "unusual_device_activity"
]

df["indicator_count"] = df[indicator_columns].sum(axis=1)

df["investigation_status"] = df["indicator_count"].apply(
    lambda count: "REVIEW REQUIRED" if count > 0 else "NO RULE TRIGGERED"
)

# 9. Save results without original employee identifiers
output_columns = [
    "anonymous_user_id",
    "role",
    "total_logins",
    "after_hours_logins",
    "after_hours_login_ratio",
    "http_requests",
    "unique_urls",
    "unique_domains",
    "total_device_events"
] + indicator_columns + [
    "indicator_count",
    "alert_reasons",
    "investigation_status"
]

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df[output_columns].to_csv(OUTPUT_FILE, index=False)

# 10. Display summary
flagged = df[df["indicator_count"] > 0]

print("\nDETECTION SUMMARY")
print("-" * 45)
print("Users analyzed:", len(df))
print("Users requiring review:", len(flagged))

for column, description in metrics.items():
    print(
        f"{description}: "
        f"{int(df[{
            'after_hours_login_ratio': 'unusual_login',
            'http_requests': 'excessive_web_activity',
            'unique_urls': 'unusual_url_access',
            'unique_domains': 'unusual_domain_access',
            'total_device_events': 'unusual_device_activity'
        }[column]].sum())}"
    )

print("\nResults saved to:")
print(OUTPUT_FILE)

print("\nACTIVITY INDICATOR DETECTION COMPLETED")