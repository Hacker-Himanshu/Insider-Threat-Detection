
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FEATURES_FILE = BASE_DIR / "data" / "user_features.csv"
LDAP_DIR = BASE_DIR / "dataset" / "r1" / "LDAP"

print("=" * 60)
print("LDAP AND ACTIVITY USER MAPPING CHECK")
print("=" * 60)

# Check feature file
if not FEATURES_FILE.exists():
    raise FileNotFoundError(FEATURES_FILE)

features = pd.read_csv(FEATURES_FILE)

if "user" not in features.columns:
    raise ValueError("The user column is missing from user_features.csv")

activity_users = set(
    features["user"].dropna().astype(str).str.strip().str.lower()
)

print("\nActivity data:")
print("Total users:", len(activity_users))

# Load LDAP monthly snapshots
ldap_files = sorted(LDAP_DIR.glob("*.csv"))

if not ldap_files:
    raise FileNotFoundError("No LDAP CSV files found.")

ldap_frames = []

for file in ldap_files:
    df = pd.read_csv(file, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()

    required = {"user_id", "Role"}

    if not required.issubset(df.columns):
        print("Skipping file with unexpected columns:", file.name)
        continue

    df["user_id"] = df["user_id"].astype(str).str.strip()
    df["Role"] = df["Role"].astype(str).str.strip()
    df["snapshot_month"] = file.stem

    ldap_frames.append(df[["user_id", "Role", "snapshot_month"]])

if not ldap_frames:
    raise ValueError("No valid LDAP files were found.")

ldap = pd.concat(ldap_frames, ignore_index=True)

ldap_users = set(
    ldap["user_id"].dropna().str.lower()
)

matched_users = activity_users.intersection(ldap_users)

print("\nLDAP data:")
print("Monthly files:", len(ldap_files))
print("Unique LDAP users:", len(ldap_users))

print("\nMapping results:")
print("Matched users:", len(matched_users))
print("Activity users without LDAP match:",
      len(activity_users - ldap_users))

if activity_users:
    coverage = len(matched_users) / len(activity_users) * 100
else:
    coverage = 0

print(f"LDAP mapping coverage: {coverage:.2f}%")

if coverage == 0:
    print("\nWARNING: No exact user-ID matches.")
    print("We must investigate identifier formats before joining.")

elif coverage < 100:
    print("\nPARTIAL MATCH: Some users need mapping investigation.")

else:
    print("\nSUCCESS: All activity users have LDAP matches.")

print("\nMapping check completed.")
