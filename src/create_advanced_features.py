

import pandas as pd
from pathlib import Path

# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "dataset" / "r1"

OUTPUT_PATH = BASE_DIR / "data" / "user_features_enhanced.csv"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("ADVANCED INSIDER THREAT FEATURE ENGINEERING")
print("=" * 65)


def after_hours(timestamp):
    """After-hours definition: 18:00 to 06:00."""
    hour = timestamp.dt.hour

    return (hour >= 18) | (hour < 6)


# ---------------------------------------------------------
# 1. AUTHENTICATION FEATURES
# ---------------------------------------------------------

print("\n[1/3] Processing authentication data...")

logon = pd.read_csv(DATASET_PATH / "logon.csv")

logon["activity"] = (
    logon["activity"].astype(str).str.lower().str.strip()
)

logon["date"] = pd.to_datetime(
    logon["date"],
    format="%m/%d/%Y %H:%M:%S",
    errors="coerce"
)

logins = logon[logon["activity"] == "logon"].copy()
logoffs = logon[logon["activity"] == "logoff"].copy()

logins["after_hours"] = after_hours(logins["date"])
logins["weekend"] = logins["date"].dt.dayofweek >= 5
logins["login_day"] = logins["date"].dt.date

login_features = logins.groupby("user").agg(
    total_logins=("id", "count"),
    after_hours_logins=("after_hours", "sum"),
    unique_login_pcs=("pc", "nunique"),
    unique_login_days=("login_day", "nunique"),
    weekend_logins=("weekend", "sum")
)

logoff_features = logoffs.groupby("user").agg(
    total_logoffs=("id", "count")
)

auth_features = login_features.join(
    logoff_features,
    how="outer"
)

print("Authentication users:", len(auth_features))


# ---------------------------------------------------------
# 2. DEVICE FEATURES
# ---------------------------------------------------------

print("\n[2/3] Processing device activity...")

device = pd.read_csv(DATASET_PATH / "device.csv")

device["activity"] = (
    device["activity"].astype(str).str.lower().str.strip()
)

device["date"] = pd.to_datetime(
    device["date"],
    format="%m/%d/%Y %H:%M:%S",
    errors="coerce"
)

device["event_day"] = device["date"].dt.date

device_features = device.groupby("user").agg(
    total_device_events=("id", "count"),
    unique_device_pcs=("pc", "nunique"),
    unique_device_days=("event_day", "nunique")
)

connects = (
    device[device["activity"] == "connect"]
    .groupby("user")
    .size()
    .rename("device_connects")
)

disconnects = (
    device[device["activity"] == "disconnect"]
    .groupby("user")
    .size()
    .rename("device_disconnects")
)

device_features = device_features.join(connects, how="left")
device_features = device_features.join(disconnects, how="left")

print("Device users:", len(device_features))


# ---------------------------------------------------------
# 3. NETWORK / HTTP FEATURES
# ---------------------------------------------------------

print("\n[3/3] Processing HTTP data in chunks...")

http_path = DATASET_PATH / "http.csv"

http_features = {}

for chunk_number, http in enumerate(
    pd.read_csv(
        http_path,
        header=None,
        names=["id", "date", "user", "pc", "url"],
        chunksize=200_000
    ),
    start=1
):

    print(f"Processing HTTP chunk {chunk_number}...")

    http["date"] = pd.to_datetime(
        http["date"],
        format="%m/%d/%Y %H:%M:%S",
        errors="coerce"
    )

    http["after_hours"] = after_hours(http["date"])
    http["event_day"] = http["date"].dt.date

    http["domain"] = (
        http["url"]
        .astype(str)
        .str.extract(
            r"(?i)^https?://([^/:?#]+)",
            expand=False
        )
        .fillna("")
        .str.lower()
    )

    for user, group in http.groupby("user", sort=False):

        if pd.isna(user):
            continue

        if user not in http_features:
            http_features[user] = {
                "http_requests": 0,
                "after_hours_http": 0,
                "http_pcs": set(),
                "http_urls": set(),
                "http_domains": set(),
                "http_days": set()
            }

        record = http_features[user]

        record["http_requests"] += len(group)

        record["after_hours_http"] += int(
            group["after_hours"].sum()
        )

        record["http_pcs"].update(
            group["pc"].dropna().astype(str).unique()
        )

        record["http_urls"].update(
            group["url"].dropna().astype(str).unique()
        )

        record["http_domains"].update(
            group.loc[
                group["domain"] != "", "domain"
            ].unique()
        )

        record["http_days"].update(
            group["event_day"].dropna().unique()
        )


# Convert exact unique sets into counts
http_rows = []

for user, values in http_features.items():

    http_rows.append({
        "user": user,
        "http_requests": values["http_requests"],
        "after_hours_http": values["after_hours_http"],
        "unique_http_pcs": len(values["http_pcs"]),
        "unique_urls": len(values["http_urls"]),
        "unique_domains": len(values["http_domains"]),
        "unique_http_days": len(values["http_days"])
    })

http_features_df = pd.DataFrame(http_rows)

if not http_features_df.empty:
    http_features_df = http_features_df.set_index("user")

print("HTTP users:", len(http_features_df))


# ---------------------------------------------------------
# 4. COMBINE ALL FEATURES
# ---------------------------------------------------------

print("\nCombining behavioural features...")

features = auth_features.join(
    device_features,
    how="outer"
)

features = features.join(
    http_features_df,
    how="outer"
)

features = features.fillna(0)

# Convert event counts to integers
for column in features.columns:
    features[column] = pd.to_numeric(
        features[column],
        errors="coerce"
    ).fillna(0)


# ---------------------------------------------------------
# 5. DERIVED BEHAVIOURAL FEATURES
# ---------------------------------------------------------

print("Calculating derived features...")

features["after_hours_login_ratio"] = (
    features["after_hours_logins"]
    / features["total_logins"].replace(0, 1)
)

features["after_hours_http_ratio"] = (
    features["after_hours_http"]
    / features["http_requests"].replace(0, 1)
)

features["logins_per_active_day"] = (
    features["total_logins"]
    / features["unique_login_days"].replace(0, 1)
)

features["http_requests_per_active_day"] = (
    features["http_requests"]
    / features["unique_http_days"].replace(0, 1)
)

features["http_requests_per_login"] = (
    features["http_requests"]
    / features["total_logins"].replace(0, 1)
)

features["device_events_per_login"] = (
    features["total_device_events"]
    / features["total_logins"].replace(0, 1)
)

features["urls_per_100_requests"] = (
    features["unique_urls"]
    / features["http_requests"].replace(0, 1)
) * 100

features["domains_per_100_requests"] = (
    features["unique_domains"]
    / features["http_requests"].replace(0, 1)
) * 100

features["device_connect_disconnect_ratio"] = (
    features["device_connects"]
    / features["device_disconnects"].replace(0, 1)
)


# ---------------------------------------------------------
# 6. FINAL OUTPUT
# ---------------------------------------------------------

features.reset_index(inplace=True)

features.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\n" + "=" * 65)
print("ADVANCED FEATURE ENGINEERING COMPLETED")
print("=" * 65)

print("Total users:", len(features))
print("Total features:", len(features.columns) - 1)

print("\nGenerated features:")
print(features.columns.tolist())

print("\nOutput file:")
print(OUTPUT_PATH)

print("\nFirst five records:")
print(features.head().to_string(index=False))

print("\n" + "=" * 65)
