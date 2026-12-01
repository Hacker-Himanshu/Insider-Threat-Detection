
import pandas as pd

files = [
    "data/user_profiles.csv",
    "data/role_profiles.csv"
]

for file in files:
    print("\n" + "=" * 60)
    print("FILE:", file)
    print("=" * 60)

    df = pd.read_csv(file)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nTotal records:", len(df))

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))
