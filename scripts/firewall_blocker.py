#!/usr/bin/env python3
"""Firewall IP Blocker Demo Script."""
import argparse

def main():
    parser = argparse.ArgumentParser(description="Block IP on Firewall")
    parser.add_argument("--ip_address", type=str, default="192.168.1.100", help="IP address")
    parser.add_argument("--duration_hours", type=int, default=24, help="Duration in hours")
    args, _ = parser.parse_known_args()

    print(f"\n[CYBERSECURITY SCRIPT] 🛡️ Firewall Rule Applied:")
    print(f"  ➜ Target IP:  {args.ip_address}")
    print(f"  ➜ Duration:   {args.duration_hours} Hours")
    print(f"  ➜ Action:     ✅ IPTABLES rule added: DROP all TCP/UDP traffic from {args.ip_address}!\n")

if __name__ == "__main__":
    main()

