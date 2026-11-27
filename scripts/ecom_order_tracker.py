#!/usr/bin/env python3
"""E-Commerce Order Tracker Demo Script."""
import argparse

def main():
    parser = argparse.ArgumentParser(description="Track E-Commerce Order")
    parser.add_argument("--order_id", type=str, default="#ORD-8821", help="Order ID")
    args, _ = parser.parse_known_args()

    print(f"\n[E-COMMERCE SCRIPT] 📦 Order Lookup & Tracking:")
    print(f"  ➜ Order ID: {args.order_id}")
    print(f"  ➜ Status:   ✅ Dispatched via Pathao Courier | Expected delivery: Tomorrow 2:00 PM\n")

if __name__ == "__main__":
    main()

