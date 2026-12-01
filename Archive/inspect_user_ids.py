
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

LOGON_FILE = BASE_DIR / "dataset" / "r1" / "logon.csv"
LDAP_FILE = BASE_DIR / "dataset" / "r1" / "LDAP" / "2009-12.csv"

print("=" * 55)
print("USER ID FORMAT INSPECTION")
print("=" * 55)

# Inspect activity usernames
logon = pd.read_csv(LOGON_FILE, usecols=["user"])

activity_ids = (
    logon["user"]
    .dropna()
    .astype(str)
    .unique()
)

print("\nACTIVITY USER ID EXAMPLES")
for user_id in activity_ids[:10]:
    print(repr(user_id))

# Inspect LDAP identifiers
ldap = pd.read_csv(LDAP_FILE, usecols=["user_id"])

ldap_ids = (
    ldap["user_id"]
    .dropna()
    .astype(str)
    .unique()
)

print("\nLDAP USER ID EXAMPLES")
for user_id in ldap_ids[:10]:
    print(repr(user_id))

print("\nTOTAL UNIQUE IDENTIFIERS")
print("Activity:", len(activity_ids))
print("LDAP:", len(ldap_ids))

print("\nINSPECTION COMPLETED")
