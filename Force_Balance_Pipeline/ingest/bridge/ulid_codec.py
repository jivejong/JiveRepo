"""Shared Crockford Base32 ULID encoding and timestamp decoding for desktop packages (stdlib only)."""

CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def encode_ulid(timestamp_ms, randomness):
    """Encode a 48-bit millisecond timestamp and 80 random bits as 26 Crockford base32 characters."""
    if not 0 <= timestamp_ms < (1 << 48):
        raise ValueError("ULID timestamp must fit in 48 bits")
    if not 0 <= randomness < (1 << 80):
        raise ValueError("ULID randomness must fit in 80 bits")
    value = (timestamp_ms << 80) | randomness
    chars = []
    for _ in range(26):
        chars.append(CROCKFORD[value & 31])
        value >>= 5
    return "".join(reversed(chars))


def decode_ulid_time(ulid):
    """Decode the 10-character timestamp prefix of a ULID to integer milliseconds."""
    value = 0
    for char in ulid[:10]:
        value = value * 32 + CROCKFORD.index(char)
    return value
