import argparse
import os
from hardware import get_motherboard_serial, get_offset
from pi_keystream import preview_keystream
from encryptor import encrypt_file, decrypt_file, simulate_wrong_machine


BANNER = """
╔══════════════════════════════════════════════════╗
║          PI-LOCK  File Encryption Tool           ║
║   Hardware-Locked  |  Pi Key Stream  |  XOR     ║
╚══════════════════════════════════════════════════╝
"""


def show_hardware_info():
    serial = get_motherboard_serial()
    offset = get_offset(serial)
    print(f"\n{'─'*50}")
    print(f"  HARDWARE FINGERPRINT")
    print(f"{'─'*50}")
    print(f"  Motherboard Serial : {serial}")
    print(f"  Pi Offset (last 3) : {offset}")
    print(f"{'─'*50}")
    preview_keystream(offset, preview_len=20)
    return serial, offset


def demo_full_flow():
    print(BANNER)
    print("Running FULL DEMO...\n")

    serial, correct_offset = show_hardware_info()

    test_file      = "test_secret.txt"
    encrypted_file = "test_secret.pienc"
    decrypted_ok   = "test_decrypted_OK.txt"
    decrypted_bad  = "test_decrypted_BAD.txt"

    # Create a sample plaintext file
    with open(test_file, "w") as f:
        f.write("TOP SECRET MESSAGE\n")
        f.write("Project codename: APOLLO\n")
        f.write("Launch date: 2025-03-17\n")
        f.write("This file is hardware-locked.\n")

    print(f"Created test file : {test_file}")
    print(f"Contents:\n")
    with open(test_file) as f:
        print(f.read())

    # Encrypt
    encrypt_file(test_file, encrypted_file, correct_offset)

    # Show encrypted bytes
    with open(encrypted_file, "rb") as f:
        enc_data = f.read()
    print(f"Encrypted file (first 30 bytes):")
    print(f"  {list(enc_data[8:38])}\n")

    # Decrypt with CORRECT offset
    print("─── DECRYPTION: CORRECT MACHINE ───")
    decrypt_file(encrypted_file, decrypted_ok, correct_offset)
    with open(decrypted_ok) as f:
        print(f"Recovered contents:\n\n{f.read()}")

    # Decrypt with WRONG offset (simulate different machine)
    wrong_offset = (correct_offset + 137) % 1000
    simulate_wrong_machine(encrypted_file, decrypted_bad, correct_offset, wrong_offset)

    # Summary
    print(f"\n{'='*50}")
    print(f"  SUMMARY")
    print(f"{'='*50}")
    print(f"  Correct machine (offset={correct_offset})  -->  File readable   OK")
    print(f"  Wrong machine   (offset={wrong_offset})  -->  File garbled    FAIL")
    print(f"  Encryption is hardware-locked to this machine")
    print(f"{'='*50}\n")


def main():
    print(BANNER)
    parser = argparse.ArgumentParser(
        description="PI-LOCK: Hardware-locked file encryption using Pi key stream"
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("info",    help="Show hardware fingerprint and Pi offset")
    subparsers.add_parser("demo",    help="Run full end-to-end demonstration")

    enc = subparsers.add_parser("encrypt", help="Encrypt a file")
    enc.add_argument("input",  help="Path to input file")
    enc.add_argument("output", help="Path for encrypted output (.pienc)")

    dec = subparsers.add_parser("decrypt", help="Decrypt a .pienc file")
    dec.add_argument("input",  help="Path to .pienc file")
    dec.add_argument("output", help="Path for decrypted output")

    args = parser.parse_args()

    if args.command == "info":
        show_hardware_info()

    elif args.command == "encrypt":
        _, offset = show_hardware_info()
        encrypt_file(args.input, args.output, offset)

    elif args.command == "decrypt":
        _, offset = show_hardware_info()
        decrypt_file(args.input, args.output, offset)

    elif args.command == "demo":
        demo_full_flow()

    else:
        parser.print_help()
        print("\n  Tip: Run   python main.py demo   for a full walkthrough\n")


if __name__ == "__main__":
    main()