#!/usr/bin/env python3
"""Kubernetes Pod Scaler Demo Script."""
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description="Scale Kubernetes Deployments")
    parser.add_argument("--deployment", type=str, default="web-app", help="Deployment name")
    parser.add_argument("--replicas", type=int, default=3, help="Number of replicas")
    args, _ = parser.parse_known_args()

    print(f"\n[KUBERNETES SCRIPT] ☸️ Pod Scaling Executed:")
    print(f"  ➜ Deployment: {args.deployment}")
    print(f"  ➜ Replicas:   {args.replicas}")
    print(f"  ➜ Status:     ✅ Scaled to {args.replicas} pods. Ready: {args.replicas}/{args.replicas} pods healthy!\n")

if __name__ == "__main__":
    main()
