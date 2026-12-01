
import hashlib
import hmac
import secrets
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Private key file: must never be uploaded to GitHub
KEY_FILE = BASE_DIR / ".privacy_key"


def get_privacy_key():
    """
    Load an existing secret key or create one.
    The same key must be retained to keep IDs consistent.
    """

    if KEY_FILE.exists():
        return KEY_FILE.read_bytes()

    key = secrets.token_bytes(32)
    KEY_FILE.write_bytes(key)

    print("New privacy key created.")
    print("Keep this key private and backed up securely.")

    return key


def pseudonymize_user(user_id, key=None):
    """
    Convert an employee identifier into a stable pseudonymous ID.
    """

    if user_id is None:
        return None

    user_id = str(user_id).strip()

    if not user_id:
        return None

    if key is None:
        key = get_privacy_key()

    digest = hmac.new(
        key,
        user_id.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    return "USER_" + digest[:12].upper()


def pseudonymize_dataframe(df, user_column, key=None):
    """
    Add a pseudonymous user ID column.
    Keep the original column out of exported analysis data.
    """

    if user_column not in df.columns:
        raise ValueError(
            f"Column '{user_column}' not found."
        )

    if key is None:
        key = get_privacy_key()

    result = df.copy()

    result["anonymous_user_id"] = (
        result[user_column]
        .apply(lambda value: pseudonymize_user(value, key))
    )

    result = result.drop(columns=[user_column])

    return result


if __name__ == "__main__":

    print("=" * 55)
    print("USER IDENTIFIER PRIVACY TEST")
    print("=" * 55)

    key = get_privacy_key()

    # Example user IDs from different activity sources
    test_users = [
        "BMS0001",
        "KM0002",
        "DOC0003",
        "BMS0001"
    ]

    for user in test_users:
        print(
            f"{user}  ->  "
            f"{pseudonymize_user(user, key)}"
        )

    first = pseudonymize_user("BMS0001", key)
    second = pseudonymize_user("BMS0001", key)

    assert first == second

    print("\nConsistency test: PASSED")
    print("Privacy test completed.")
