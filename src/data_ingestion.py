
import pandas as pd
from pathlib import Path

# Standard project location
BASE_DIR = Path(__file__).resolve().parent.parent

# Expected source columns
EXPECTED_COLUMNS = {
    "logon.csv": ["id", "date", "user", "pc", "activity"],
    "device.csv": ["id", "date", "user", "pc", "activity"],
    "http.csv": ["id", "date", "user", "pc", "url"]
}

LDAP_COLUMNS = [
    "employee_name",
    "user_id",
    "Domain",
    "Email",
    "Role"
]


def load_event_file(dataset_dir, filename):
    """Load a smaller authentication or device CSV."""

    path = Path(dataset_dir) / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    df = pd.read_csv(path)

    expected = EXPECTED_COLUMNS[filename]
    missing = set(expected) - set(df.columns)

    if missing:
        raise ValueError(
            f"{filename} is missing columns: {sorted(missing)}"
        )

    df["date"] = pd.to_datetime(
        df["date"],
        dayfirst=True,
        errors="coerce"
    )

    return df


def iter_http_events(dataset_dir, chunksize=200_000):
    """Read large HTTP activity data without loading it all at once."""

    path = Path(dataset_dir) / "http.csv"

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    for chunk in pd.read_csv(
        path,
        header=None,
        names=EXPECTED_COLUMNS["http.csv"],
        chunksize=chunksize
    ):
        chunk["date"] = pd.to_datetime(
            chunk["date"],
            dayfirst=True,
            errors="coerce"
        )

        yield chunk


def load_ldap_directory(dataset_dir):
    """Combine monthly LDAP employee directory snapshots."""

    ldap_dir = Path(dataset_dir) / "LDAP"

    if not ldap_dir.exists():
        raise FileNotFoundError(
            f"LDAP folder not found: {ldap_dir}"
        )

    files = sorted(ldap_dir.glob("*.csv"))

    if not files:
        raise FileNotFoundError("No LDAP CSV files found.")

    frames = []

    for file in files:
        df = pd.read_csv(file)

        missing = set(LDAP_COLUMNS) - set(df.columns)

        if missing:
            raise ValueError(
                f"{file.name} is missing columns: {sorted(missing)}"
            )

        df["snapshot_month"] = file.stem
        frames.append(df)

    directory = pd.concat(frames, ignore_index=True)

    return directory


def inspect_dataset(dataset_dir):
    """Show available data sources without loading large files."""

    dataset_dir = Path(dataset_dir)

    print("\nDATA SOURCE INVENTORY")
    print("=" * 55)

    for filename in EXPECTED_COLUMNS:
        path = dataset_dir / filename

        if path.exists():
            print(f"{filename}: AVAILABLE")
        else:
            print(f"{filename}: NOT AVAILABLE")

    ldap_dir = dataset_dir / "LDAP"
    ldap_count = len(list(ldap_dir.glob("*.csv"))) if ldap_dir.exists() else 0

    print(f"LDAP monthly files: {ldap_count}")
    print("=" * 55)


if __name__ == "__main__":

    dataset_path = BASE_DIR / "dataset" / "r1"

    inspect_dataset(dataset_path)

    print("\nLoading authentication data...")
    logon = load_event_file(dataset_path, "logon.csv")
    print(f"Logon records loaded: {len(logon):,}")

    print("\nLoading device data...")
    device = load_event_file(dataset_path, "device.csv")
    print(f"Device records loaded: {len(device):,}")

    print("\nLoading LDAP directory...")
    ldap = load_ldap_directory(dataset_path)
    print(f"LDAP records loaded: {len(ldap):,}")

    print("\nChecking HTTP chunk reader...")
    http_iterator = iter_http_events(dataset_path)

    first_chunk = next(http_iterator, None)

    if first_chunk is not None:
        print(f"First HTTP chunk loaded: {len(first_chunk):,} records")
    else:
        print("HTTP file contains no records.")

    print("\nDATA INGESTION TEST COMPLETED")
