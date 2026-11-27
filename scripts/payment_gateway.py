#!/usr/bin/env python3
"""
Fintech Payment Refund Gateway Simulator.
Simulates processing customer refunds via bKash, Nagad, Visa or Rocket.
"""
import argparse

def main():
    parser = argparse.ArgumentParser(description="Payment Gateway Refund Processor")
    parser.add_argument("--order_id", type=str, default="#ORD-00000", help="Customer order ID")
    parser.add_argument("--amount_bdt", type=float, default=0.0, help="Refund amount in BDT")
    parser.add_argument("--gateway", type=str, default="bKash", help="Payment gateway provider")
    args, _ = parser.parse_known_args()

    print(f"\n💳 [PAYMENT GATEWAY] Processing Instant Refund:")
    print(f"   ▶ Order Reference:  {args.order_id}")
    print(f"   ▶ Refund Channel:   {args.gateway.upper()}")
    print(f"   ▶ Amount Credited:  ৳ {args.amount_bdt:,.2f} BDT")
    print(f"   ▶ Gateway Txn ID:   TXN-{abs(hash(args.order_id)) % 100000000}")
    print(f"   ✅ Refund status: SETTLED & COMPLETED successfully!")

if __name__ == "__main__":
    main()
