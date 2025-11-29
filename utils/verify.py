import os

# You will set this same secret in the Google Form.
# Better: set via environment variable TDS_SECRET.
CONFIGURED_SECRET = os.getenv("TDS_SECRET", "CHANGE_ME_SECRET")


def verify_secret(incoming: str) -> bool:
    """
    Constant-time-ish comparison to avoid timing leaks.
    """
    if incoming is None:
        return False
    if len(incoming) != len(CONFIGURED_SECRET):
        return False
    # simple constant-ish compare
    result = 0
    for a, b in zip(incoming, CONFIGURED_SECRET):
        result |= ord(a) ^ ord(b)
    return result == 0
