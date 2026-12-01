
import pandas as pd
from pathlib import Path

from privacy import pseudonymize_user, get_privacy_key

BASE_DIR = Path(__file__).resolve().parent.parent

FEATURE_FILE = BASE_DIR / "data" / "user_features_enhanced.csv"
RESULT_FILE = BASE_DIR / "results" / "insider_threat_results.csv"
LDAP_DIR = BASE_DIR / "dataset" / "r1" / "LDAP"

USER_OUTPUT = BASE_DIR / "data" / "user_profiles.csv"
ROLE_OUTPUT = BASE_DIR / "data" / "role_profiles.csv"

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


def normalize_user(value):
    value = str(value).strip().lower()

    if "/" in value:
        value = value.split("/")[-1]

    return value


print("=" * 60)
print("BEHAVIOURAL PROFILE GENERATION")
print("=" * 60)

# 1. Load existing activity analysis
source_file = RESULT_FILE if RESULT_FILE.exists() else FEATURE_FILE
users = pd.read_csv(source_file)

key = get_privacy_key()

# 2. Load all monthly LDAP records
ldap_frames = []

for file in sorted(LDAP_DIR.glob("*.csv")):
    df = pd.read_csv(file)
    df.columns = df.columns.str.strip()

    df["normalized_user"] = df["user_id"].apply(normalize_user)

    df["anonymous_user_id"] = df["normalized_user"].apply(
        lambda value: pseudonymize_user(value, key)
    )

    df["snapshot_month"] = file.stem

    ldap_frames.append(
        df[["anonymous_user_id", "Role", "snapshot_month"]]
    )

ldap = pd.concat(ldap_frames, ignore_index=True)

ldap = (
    ldap.sort_values("snapshot_month")
    .drop_duplicates("anonymous_user_id", keep="last")
)

# 3. Join activity and LDAP roles using pseudonymous IDs
profiles = users.merge(
    ldap,
    on="anonymous_user_id",
    how="left",
    validate="one_to_one"
)

matched = profiles["Role"].notna().sum()

print(f"\nUsers processed: {len(profiles)}")
print(f"Users with LDAP roles: {matched}")

matched = profiles["Role"].notna().sum()

print(f"\nUsers processed: {len(profiles)}")
print(f"Users with LDAP roles: {matched}")



# 5. Select behavioural feature columns
available_features = [
    col for col in FEATURE_COLUMNS
    if col in profiles.columns
]

if not available_features:
    raise ValueError("No behavioural features found.")

# 6. Connect Isolation Forest results to user profiles

if not RESULT_FILE.exists():
    raise FileNotFoundError(
        f"Model results not found: {RESULT_FILE}"
    )

# Users not flagged by Isolation Forest form the reference cohort.
profiles["reference_cohort"] = (
    profiles["isolation_anomaly"] == 0
)

# 7. Create individual user profiles
user_profiles = profiles[
    ["anonymous_user_id", "Role", "snapshot_month"]
    + available_features
    + ["reference_cohort"]
].copy()

user_profiles = user_profiles.rename(
    columns={"Role": "role"}
)

USER_OUTPUT.parent.mkdir(parents=True, exist_ok=True)

user_profiles.to_csv(USER_OUTPUT, index=False)

# 8. Create role-based reference profiles
reference_users = profiles[
    profiles["reference_cohort"]
    & profiles["Role"].notna()
].copy()

role_profiles = (
    reference_users
    .groupby("Role")[available_features]
    .agg(["mean", "median", "std"])
)

role_profiles.columns = [
    f"{feature}_{stat}"
    for feature, stat in role_profiles.columns
]

role_profiles = role_profiles.reset_index()
role_profiles = role_profiles.rename(
    columns={"Role": "role"}
)

role_profiles["reference_user_count"] = (
    reference_users.groupby("Role")
    .size()
    .values
)

role_profiles.to_csv(ROLE_OUTPUT, index=False)

# 9. Display results
print("\nROLE DISTRIBUTION")
print(user_profiles["role"].value_counts(dropna=False))

print("\nReference users:", len(reference_users))
print("Roles profiled:", len(role_profiles))

print("\nSaved files:")
print(USER_OUTPUT)
print(ROLE_OUTPUT)

print("\nBEHAVIOURAL PROFILE GENERATION COMPLETED")
