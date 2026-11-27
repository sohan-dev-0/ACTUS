#!/usr/bin/env python3
"""Agricultural Irrigation Pump Demo Script."""
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description="Control Drip Irrigation Pump")
    parser.add_argument("--zone_id", type=str, default="zone-A", help="Zone ID")
    parser.add_argument("--duration_mins", type=int, default=30, help="Duration in minutes")
    args, _ = parser.parse_known_args()

    print(f"\n[IRRIGATION SCRIPT] 💧 Agricultural Drip Pump Executed:")
    print(f"  ➜ Zone:     {args.zone_id}")
    print(f"  ➜ Duration: {args.duration_mins} Minutes")
    print(f"  ➜ Status:   ✅ Motor pump active at 50 Liters/min flow rate. Timer started!\n")

if __name__ == "__main__":
    main()
