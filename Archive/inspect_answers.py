import pandas as pd
from pathlib import Path

file_path = Path("dataset/answers/insiders.csv")

print("=" * 60)
print("CERT ANSWER KEY INSPECTION")
print("=" * 60)

df = pd.read_csv(file_path)

print("\nRows:", len(df))
print("Columns:", list(df.columns))

print("\nFirst 10 rows:")
print(df.head(10).to_string(index=False))

print("\nDataset values:")
print(df["dataset"].value_counts().sort_index())

print("\nUnique datasets:")
print(sorted(df["dataset"].astype(str).unique()))

print("\nUsers in answer key:", df["user"].nunique())

print("\nMissing values:")
print(df.isnull().sum())

print("\n" + "=" * 60)
print("INSPECTION COMPLETE")
print("=" * 60)