#!/usr/bin/env python3
"""Workstation Screen Lock Demo Script."""
import argparse

def main():
    parser = argparse.ArgumentParser(description="Lock Workstation Screen")
    parser.add_argument("--lock", action="store_true", default=True, help="Lock screen")
    args, _ = parser.parse_known_args()

    print(f"\n[SECURITY SCRIPT] 🔒 Workstation Display:")
    print(f"  ➜ Action: Lock Screen")
    print(f"  ➜ Status: ✅ Workstation locked. User authentication required to unlock.\n")

if __name__ == "__main__":
    main()

