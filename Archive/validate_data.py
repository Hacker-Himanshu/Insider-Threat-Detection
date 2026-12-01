
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset" / "r1"
LDAP_DIR = DATASET_DIR / "LDAP"

# Expected columns
EXPECTED_COLUMNS = {
    "logon.csv": ["id", "date", "user", "pc", "activity"],
    "device.csv": ["id", "date", "user", "pc", "activity"],
    "http.csv": ["id", "date", "user", "pc", "url"]
}

print("=" * 65)
print("INSIDER THREAT DETECTION - DATA VALIDATION")
print("=" * 65)

inventory = []


def validate_csv(file_path, expected_columns, header=True):
    """Check file availability, columns and readability."""

    if not file_path.exists():
        print(f"\nMISSING: {file_path.name}")
        return

    try:
        if header:
            sample = pd.read_csv(file_path, nrows=5)
        else:
            sample = pd.read_csv(
                file_path,
                header=None,
                names=expected_columns,
                nrows=5
            )

        actual_columns = list(sample.columns)

        missing = [
            col for col in expected_columns
            if col not in actual_columns
        ]

        status = "PASS" if not missing else "CHECK COLUMNS"

        print(f"\nFile: {file_path.name}")
        print(f"Status: {status}")
        print(f"Columns: {actual_columns}")

        if missing:
            print(f"Missing columns: {missing}")

        inventory.append({
            "file": str(file_path.relative_to(BASE_DIR)),
            "status": status,
            "columns": ", ".join(map(str, actual_columns))
        })

    except Exception as error:
        print(f"\nERROR: {file_path.name}")
        print(error)

        inventory.append({
            "file": str(file_path.relative_to(BASE_DIR)),
            "status": "ERROR",
            "columns": ""
        })


# 1. Validate logon and device files
for filename in ["logon.csv", "device.csv"]:
    validate_csv(
        DATASET_DIR / filename,
        EXPECTED_COLUMNS[filename]
    )


# 2. Validate HTTP file without loading all its data
validate_csv(
    DATASET_DIR / "http.csv",
    EXPECTED_COLUMNS["http.csv"],
    header=False
)


# 3. Validate monthly LDAP files
print("\n" + "=" * 65)
print("LDAP DIRECTORY VALIDATION")
print("=" * 65)

ldap_files = sorted(LDAP_DIR.glob("*.csv"))

if not ldap_files:
    print("No LDAP CSV files found.")
else:
    ldap_columns = [
        "employee_name",
        "user_id",
        "Domain",
        "Email",
        "Role"
    ]

    for file_path in ldap_files:
        validate_csv(
            file_path,
            ldap_columns
        )

# 4. Save inventory
inventory_path = BASE_DIR / "results" / "data_inventory.csv"
inventory_path.parent.mkdir(parents=True, exist_ok=True)

pd.DataFrame(inventory).to_csv(
    inventory_path,
    index=False
)

print("\n" + "=" * 65)
print("DATA VALIDATION COMPLETED")
print("=" * 65)

print(f"LDAP files found: {len(ldap_files)}")
print(f"Inventory saved: {inventory_path}")
