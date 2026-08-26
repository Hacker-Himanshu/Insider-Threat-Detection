import pandas as pd
from pathlib import Path


# ---------------------------------------------------------
# Paths
# ---------------------------------------------------------

DATASET_PATH = Path("dataset/r1")
OUTPUT_PATH = Path("data/user_features.csv")

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)


print("=" * 60)
print("CERT R1 FEATURE ENGINEERING")
print("=" * 60)


# ---------------------------------------------------------
# 1. LOGON FEATURES
# ---------------------------------------------------------

print("\n[1/3] Processing logon.csv...")

logon = pd.read_csv(DATASET_PATH / "logon.csv")

logon["date"] = pd.to_datetime(
    logon["date"],
    dayfirst=True,
    errors="coerce"
)

# Only count Logon events
logins = logon[logon["activity"].str.lower() == "logon"].copy()

# Only count Logoff events
logoffs = logon[logon["activity"].str.lower() == "logoff"].copy()

# After-hours definition:
# 18:00 - 06:00
logins["hour"] = logins["date"].dt.hour

logins["after_hours"] = (
    (logins["hour"] >= 18) |
    (logins["hour"] < 6)
)

login_features = logins.groupby("user").agg(
    total_logins=("id", "count"),
    after_hours_logins=("after_hours", "sum"),
    unique_login_pcs=("pc", "nunique")
)

logoff_features = logoffs.groupby("user").agg(
    total_logoffs=("id", "count")
)

logon_features = login_features.join(
    logoff_features,
    how="outer"
).fillna(0)


print(f"Users from logon data: {len(logon_features):,}")


# ---------------------------------------------------------
# 2. DEVICE / USB FEATURES
# ---------------------------------------------------------

print("\n[2/3] Processing device.csv...")

device = pd.read_csv(DATASET_PATH / "device.csv")

device["date"] = pd.to_datetime(
    device["date"],
    dayfirst=True,
    errors="coerce"
)

device["activity"] = device["activity"].astype(str).str.lower()

device_features = device.groupby("user").agg(
    total_device_events=("id", "count"),
    unique_device_pcs=("pc", "nunique")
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

device_features = device_features.join(
    connects,
    how="outer"
)

device_features = device_features.join(
    disconnects,
    how="outer"
).fillna(0)

print(f"Users from device data: {len(device_features):,}")


# ---------------------------------------------------------
# 3. HTTP FEATURES
# ---------------------------------------------------------

print("\n[3/3] Processing http.csv...")

http_features = {}

# HTTP is large, so process it in chunks.
for chunk_number, http in enumerate(
    pd.read_csv(
        DATASET_PATH / "http.csv",
        header=None,
        names=["id", "date", "user", "pc", "url"],
        chunksize=200_000
    ),
    start=1
):

    print(f"Processing HTTP chunk {chunk_number}...")

    http["date"] = pd.to_datetime(
        http["date"],
        dayfirst=True,
        errors="coerce"
    )

    http["hour"] = http["date"].dt.hour

    http["after_hours"] = (
        (http["hour"] >= 18) |
        (http["hour"] < 6)
    )

    # Extract domain-like value from URL
    http["domain"] = (
        http["url"]
        .astype(str)
        .str.extract(
            r"https?://([^/]+)",
            expand=False
        )
        .fillna("")
    )

    grouped = http.groupby("user").agg(
        http_requests=("id", "count"),
        unique_http_pcs=("pc", "nunique"),
        unique_urls=("url", "nunique"),
        unique_domains=("domain", "nunique"),
        after_hours_http=("after_hours", "sum")
    )

    # Merge chunk results into dictionary
    for user, row in grouped.iterrows():

        if user not in http_features:
            http_features[user] = {
                "http_requests": 0,
                "unique_http_pcs": set(),
                "unique_urls": set(),
                "unique_domains": set(),
                "after_hours_http": 0
            }

        http_features[user]["http_requests"] += int(
            row["http_requests"]
        )

        http_features[user]["after_hours_http"] += int(
            row["after_hours_http"]
        )

        # These will be recalculated from raw values below
        http_features[user]["unique_http_pcs"].add(
            int(row["unique_http_pcs"])
        )

        http_features[user]["unique_urls"].add(
            int(row["unique_urls"])
        )

        http_features[user]["unique_domains"].add(
            int(row["unique_domains"])
        )


# Convert HTTP dictionary to DataFrame
http_rows = []

for user, values in http_features.items():

    http_rows.append({
        "user": user,
        "http_requests": values["http_requests"],
        "after_hours_http": values["after_hours_http"],
        "unique_http_pcs": sum(values["unique_http_pcs"]),
        "unique_urls": sum(values["unique_urls"]),
        "unique_domains": sum(values["unique_domains"])
    })

http_features_df = pd.DataFrame(http_rows)

if not http_features_df.empty:
    http_features_df = http_features_df.set_index("user")

print(
    f"Users from HTTP data: "
    f"{len(http_features_df):,}"
)


# ---------------------------------------------------------
# 4. COMBINE ALL FEATURES
# ---------------------------------------------------------

print("\nCombining all features...")

features = logon_features.join(
    device_features,
    how="outer"
)

features = features.join(
    http_features_df,
    how="outer"
)

features = features.fillna(0)


# Convert numerical columns to integers
for column in features.columns:
    features[column] = pd.to_numeric(
        features[column],
        errors="coerce"
    ).fillna(0)


features = features.astype(int)

features.reset_index(inplace=True)


# ---------------------------------------------------------
# 5. SAVE
# ---------------------------------------------------------

features.to_csv(
    OUTPUT_PATH,
    index=False
)


print("\n" + "=" * 60)
print("FEATURE ENGINEERING COMPLETE")
print("=" * 60)

print(f"\nOutput file:")
print(OUTPUT_PATH)

print(f"\nNumber of users: {len(features):,}")

print("\nFeature columns:")
print(list(features.columns))

print("\nFirst 10 users:")
print(features.head(10).to_string(index=False))

print("\n" + "=" * 60)