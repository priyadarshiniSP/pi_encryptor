import os
from pi_keystream import get_pi_digits

MAGIC_HEADER = b"PIENC_V1"


def encrypt_file(input_path: str, output_path: str, offset: int) -> None:
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file not found: {input_path}")

    with open(input_path, "rb") as f:
        plaintext_bytes = f.read()

    file_size = len(plaintext_bytes)
    print(f"\n[ENCRYPT] File       : {input_path}")
    print(f"[ENCRYPT] Size       : {file_size} bytes")
    print(f"[ENCRYPT] π Offset   : {offset}")

    key_stream = get_pi_digits(offset, file_size)
    print(f"[ENCRYPT] Key stream : {key_stream[:10]} ... (first 10 digits)")

    encrypted_bytes = bytes([
        plaintext_bytes[i] ^ key_stream[i]
        for i in range(file_size)
    ])

    with open(output_path, "wb") as f:
        f.write(MAGIC_HEADER)
        f.write(encrypted_bytes)

    print(f"[ENCRYPT] Output     : {output_path}")
    print(f"[ENCRYPT] Encryption complete!\n")


def decrypt_file(input_path: str, output_path: str, offset: int) -> bool:
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Encrypted file not found: {input_path}")

    with open(input_path, "rb") as f:
        raw_data = f.read()

    header = raw_data[:len(MAGIC_HEADER)]
    if header != MAGIC_HEADER:
        print("[DECRYPT] Invalid file — not a .pienc file!")
        return False

    encrypted_bytes = raw_data[len(MAGIC_HEADER):]
    file_size = len(encrypted_bytes)

    print(f"\n[DECRYPT] File       : {input_path}")
    print(f"[DECRYPT] Size       : {file_size} bytes")
    print(f"[DECRYPT] π Offset   : {offset}")

    key_stream = get_pi_digits(offset, file_size)
    print(f"[DECRYPT] Key stream : {key_stream[:10]} ... (first 10 digits)")

    decrypted_bytes = bytes([
        encrypted_bytes[i] ^ key_stream[i]
        for i in range(file_size)
    ])

    with open(output_path, "wb") as f:
        f.write(decrypted_bytes)

    print(f"[DECRYPT] Output     : {output_path}")
    print(f"[DECRYPT] Decryption complete!\n")
    return True


def simulate_wrong_machine(input_path: str, output_path: str,
                            correct_offset: int, wrong_offset: int) -> None:
    print(f"\n{'='*50}")
    print(f"  SIMULATING WRONG MACHINE DECRYPTION")
    print(f"  Correct offset : {correct_offset}")
    print(f"  Wrong offset   : {wrong_offset}")
    print(f"{'='*50}")

    decrypt_file(input_path, output_path, wrong_offset)

    with open(output_path, "rb") as f:
        garbled = f.read(50)

    print(f"[WRONG MACHINE] Raw bytes  : {list(garbled[:20])}")
    print(f"[WRONG MACHINE] As text    : {garbled.decode('utf-8', errors='replace')}")
    print(f"[WRONG MACHINE] File is unreadable on wrong hardware!\n")