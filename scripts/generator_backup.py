#!/usr/bin/env python3
"""
Industrial Generator Backup Control Script.
Simulates starting/stopping backup generator units with safety interlocks.
"""
import argparse
import time

def main():
    parser = argparse.ArgumentParser(description="Backup Generator Unit Controller")
    parser.add_argument("--duration_minutes", type=int, default=15, help="Run duration in minutes")
    parser.add_argument("--unit_id", type=str, default="GEN-01", help="Generator unit ID")
    parser.add_argument("--auto_transfer", action="store_true", default=True, help="Enable automatic transfer switch")
    args, _ = parser.parse_known_args()

    print(f"\n⚡ [GENERATOR CONTROLLER] Interlocking backup generator: {args.unit_id}")
    print(f"   ▶ Priming fuel pumps & checking coolant levels... [OK]")
    print(f"   ▶ Cranking starter motor... [RPM 1500]")
    print(f"   ▶ Automatic Transfer Switch (ATS) engaged: 415V / 50Hz grid synced")
    print(f"   ✅ Generator {args.unit_id} running smoothly! Timer set for {args.duration_minutes} minutes.")

if __name__ == "__main__":
    main()
