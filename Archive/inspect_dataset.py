import pandas as pd
from pathlib import Path

DATASET_PATH = Path("dataset/r1")

print("=" * 60)
print("CERT R1 DATASET INSPECTION")
print("=" * 60)


def inspect_file(filename, column_names=None):
    file_path = DATASET_PATH / filename

    print("\n" + "=" * 60)
    print(f"FILE: {filename}")
    print("=" * 60)

    if not file_path.exists():
        print(f"File not found: {file_path}")
        return

    try:
        if column_names:
            # Files without a header row
            df = pd.read_csv(
                file_path,
                header=None,
                names=column_names
            )
        else:
            # Files with a header row
            df = pd.read_csv(file_path)

        print(f"\nRows: {len(df):,}")
        print(f"Columns: {len(df.columns)}")

        print("\nColumn names:")
        print(list(df.columns))

        print("\nFirst 5 rows:")
        print(df.head().to_string(index=False))

        print("\nMissing values:")
        print(df.isnull().sum())

        print("\nData types:")
        print(df.dtypes)

    except Exception as e:
        print(f"Error reading {filename}: {e}")


# Logon activity
inspect_file("logon.csv")


# Device / USB activity
inspect_file("device.csv")


# HTTP activity
# HTTP file has NO header row
inspect_file(
    "http.csv",
    ["id", "date", "user", "pc", "url"]
)


print("\n" + "=" * 60)
print("INSPECTION COMPLETE")
print("=" * 60)