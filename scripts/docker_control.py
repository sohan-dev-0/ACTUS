#!/usr/bin/env python3
"""Docker Container Controller Demo Script."""
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description="Control Docker containers")
    parser.add_argument("--container", type=str, default="app-service", help="Container name")
    parser.add_argument("--action", type=str, default="restart", help="Action (start/stop/restart)")
    args, _ = parser.parse_known_args()

    print(f"\n[DOCKER SCRIPT] 🐳 Container Action Executed:")
    print(f"  ➜ Target:  {args.container}")
    print(f"  ➜ Action:  {args.action}")
    print(f"  ➜ Status:  ✅ Container '{args.container}' {args.action}ed successfully! (Exit Code: 0)\n")

if __name__ == "__main__":
    main()
