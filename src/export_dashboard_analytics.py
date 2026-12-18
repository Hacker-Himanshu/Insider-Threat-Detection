
import json
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "user_profiles.csv"
OUTPUT_FILE = BASE_DIR / "web-dashboard" / "data" / "user-analytics.json"

df = pd.read_csv(INPUT_FILE)

role_counts = (
    df.groupby("role")
    .size()
    .reset_index(name="users")
    .to_dict(orient="records")
)

analytics = {
    "totalUsers": int(len(df)),
    "referenceUsers": int(df["reference_cohort"].sum()),
    "roleCount": int(df["role"].nunique()),
    "roles": role_counts,
    "averages": {
        "totalLogins": round(float(df["total_logins"].mean()), 2),
        "afterHoursLoginRatio": round(
            float(df["after_hours_login_ratio"].mean()), 4
        ),
        "httpRequests": round(float(df["http_requests"].mean()), 2),
        "uniqueUrls": round(float(df["unique_urls"].mean()), 2),
        "deviceEvents": round(float(df["total_device_events"].mean()), 2)
    }
}

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(analytics, file, indent=2)

print("Dashboard analytics exported successfully.")
print("Users:", analytics["totalUsers"])
print("Roles:", analytics["roleCount"])
print("Output:", OUTPUT_FILE)
