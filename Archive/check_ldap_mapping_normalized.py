
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

LOGON_FILE = BASE_DIR / "dataset" / "r1" / "logon.csv"
LDAP_DIR = BASE_DIR / "dataset" / "r1" / "LDAP"


def normalize_user(value):
    """Remove domain prefix and standardize identifier."""
    value = str(value).strip().lower()

    if "/" in value:
        value = value.split("/")[-1]

    return value


print("=" * 60)
print("NORMALIZED LDAP MAPPING CHECK")
print("=" * 60)

# Read activity identifiers
logon = pd.read_csv(LOGON_FILE, usecols=["user"])

activity_users = set(
    logon["user"]
    .dropna()
    .map(normalize_user)
)

# Read all LDAP monthly files
ldap_users = set()

for file in LDAP_DIR.glob("*.csv"):
    df = pd.read_csv(file, usecols=["user_id"])

    ldap_users.update(
        df["user_id"]
        .dropna()
        .map(normalize_user)
    )

# Compare normalized identifiers
matched = activity_users.intersection(ldap_users)

print("\nActivity users:", len(activity_users))
print("LDAP users:", len(ldap_users))
print("Matched users:", len(matched))

coverage = (
    len(matched) / len(activity_users) * 100
    if activity_users else 0
)

print(f"Normalized mapping coverage: {coverage:.2f}%")

print("\nSample normalized activity IDs:")
print(list(sorted(activity_users))[:10])

print("\nSample normalized LDAP IDs:")
print(list(sorted(ldap_users))[:10])

if matched:
    print("\nMatching identifiers found.")
else:
    print("\nNo matching identifiers found.")

print("\nCHECK COMPLETED")
