from mpmath import mp


def get_pi_digits(offset: int, length: int) -> list:
    required_precision = offset + length + 50
    mp.dps = required_precision

    pi_str = mp.nstr(mp.pi, required_precision, strip_zeros=False)
    pi_digits_only = pi_str.replace("3.", "").replace(".", "")

    key_digits = pi_digits_only[offset: offset + length]
    return [int(d) for d in key_digits]


def preview_keystream(offset: int, preview_len: int = 20):
    digits = get_pi_digits(offset, preview_len)
    print(f"\nπ Key Stream Preview")
    print(f"{'─'*45}")
    print(f"  Offset      : {offset}")
    print(f"  Key stream  : {' '.join(map(str, digits))}")
    print(f"{'─'*45}\n")