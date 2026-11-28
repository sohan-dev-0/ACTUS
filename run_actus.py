#!/usr/bin/env python3
"""
ACTUS (Autonomous Causal Tool-dispatch Understanding System)
CLI Dispatcher & Interactive Edge Controller
Supports: বাংলা (Bengali), Banglish, English
100% Offline | Zero Cloud | Zero API Keys
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

from brain import OfflineBrain

ROOT_DIR = Path(__file__).parent
CONFIG_FILE = ROOT_DIR / "tools_config.json"

# ANSI Colors
GREEN = "\033[1;32m"
BLUE = "\033[1;34m"
YELLOW = "\033[1;33m"
RED = "\033[1;31m"
CYAN = "\033[1;36m"
BOLD = "\033[1m"
RESET = "\033[0m"


def load_tools() -> List[Dict[str, Any]]:
    if not CONFIG_FILE.exists():
        raise FileNotFoundError(f"Configuration file not found: {CONFIG_FILE}")
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def select_candidate_tools(query: str, tools: List[Dict[str, Any]], top_k: int = 3) -> List[Dict[str, Any]]:
    q = query.lower()
    scored = []
    for item in tools:
        score = 0
        for kw in item.get("keywords", []):
            if kw.lower() in q:
                score += 3
        if item["name"].lower() in q:
            score += 5
        if any(w in q for w in item.get("title", "").lower().split()):
            score += 1
        scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    candidates = [item for score, item in scored if score > 0][:top_k]
    if len(candidates) < top_k:
        for _, item in scored:
            if item not in candidates:
                candidates.append(item)
            if len(candidates) >= top_k:
                break
    return candidates


def execute_script(tool_name: str, args: Dict[str, Any], tools: List[Dict[str, Any]]) -> None:
    match = next((t for t in tools if t["name"] == tool_name), None)
    if not match:
        print(f"   {RED}✘ Script lookup failed for tool: {tool_name}{RESET}")
        return

    script_path = ROOT_DIR / match["script_path"]
    if not script_path.exists():
        print(f"   {RED}✘ Script file not found: {script_path}{RESET}")
        return

    cmd = [sys.executable, str(script_path)]
    for k, v in args.items():
        if isinstance(v, bool):
            if v:
                cmd.append(f"--{k}")
        else:
            cmd.extend([f"--{k}", str(v)])

    t0 = time.time()
    res = subprocess.run(cmd, capture_output=True, text=True)
    elapsed_ms = round((time.time() - t0) * 1000, 1)

    print(f"   {CYAN}🚀 Executing: {match['script_path']}{RESET}")
    if res.stdout.strip():
        print(f"   {res.stdout.strip()}")
    print(f"   {GREEN}✔ Completed in {elapsed_ms}ms (Exit: {res.returncode}){RESET}")


BENCHMARK_SUITE = [
    {
        "id": 1,
        "category": "Banglish Industrial Generator",
        "query": "backup generator ta 20 minute er jonno chalu kore dao",
        "expected_tool": "generator_start_backup",
    },
    {
        "id": 2,
        "category": "Pure Bengali Drone Agriculture",
        "query": "প্লট-০৪ এ আগে ড্রোন দিয়ে কীটনাশক স্প্রে করো",
        "expected_tool": "drone_spray_crop",
    },
    {
        "id": 3,
        "category": "English Fintech bKash Refund",
        "query": "Process a bKash refund of 2500 BDT for order #ORD-99014",
        "expected_tool": "payment_process_refund",
    },
    {
        "id": 4,
        "category": "DevOps Container Lifecycle",
        "query": "billing-service container ta restart koro",
        "expected_tool": "docker_restart_container",
    },
    {
        "id": 5,
        "category": "Cybersecurity Firewall IP Drop",
        "query": "Block malicious attacking IP 198.51.100.75 on firewall for 48 hours",
        "expected_tool": "firewall_block_ip",
    },
    {
        "id": 6,
        "category": "Negative Non-Executable Request",
        "query": "bhai amr barir chader upor helicopter land korar permission dao",
        "expected_tool": None,
    },
]


def run_benchmark(brain: OfflineBrain, tools: List[Dict[str, Any]]) -> None:
    print(f"\n{BOLD}{CYAN}{'='*65}{RESET}")
    print(f"{BOLD}{CYAN}🧪 ACTUS AUTOMATED BENCHMARK SUITE (Trilingual & Edge Latency){RESET}")
    print(f"{BOLD}{CYAN}{'='*65}{RESET}\n")

    passed = 0
    for test in BENCHMARK_SUITE:
        print(f"{BOLD}[TEST #{test['id']}] {test['category']}{RESET}")
        print(f"🗣️ Query: \"{test['query']}\"")
        candidates = select_candidate_tools(test["query"], tools, top_k=3)
        schema = [
            {"name": s["name"], "description": s["description"], "parameters": s["parameters"], "required": s.get("required", [])}
            for s in candidates
        ]

        res = brain.ask(test["query"], schema, max_new_tokens=250)
        action = res["action"] or {}
        status = action.get("status", "unknown")
        selected = action.get("selected_tool")
        arguments = action.get("arguments", {})

        is_correct = (selected == test["expected_tool"]) or (test["expected_tool"] is None and status == "unsupported")
        badge = f"{GREEN}PASS{RESET}" if is_correct else f"{RED}FAIL{RESET}"
        if is_correct:
            passed += 1

        print(f"   ⚡ Status: [{status.upper()}] | Tool: {selected} | Latency: {res['latency_ms']}ms | Result: {badge}")
        if arguments:
            print(f"   📦 Extracted Arguments: {json.dumps(arguments, ensure_ascii=False)}")
        print("-" * 65)

    print(f"\n{BOLD}🎯 Benchmark Finished: {passed}/{len(BENCHMARK_SUITE)} Tests Passed!{RESET}\n")


def interactive_mode(brain: OfflineBrain, tools: List[Dict[str, Any]]) -> None:
    print(f"\n{BOLD}{GREEN}{'='*70}{RESET}")
    print(f"{BOLD}{GREEN}🧠 ACTUS: AUTONOMOUS CAUSAL TOOL-DISPATCH UNDERSTANDING SYSTEM{RESET}")
    print(f"{CYAN}Model: 69M Parameters (INT8 Quantized ~73MB) | KV-Cache Accelerated{RESET}")
    print(f"{CYAN}Trilingual: বাংলা (Bengali), Banglish, English | 100% Offline (Zero Cloud){RESET}")
    print(f"{BOLD}{GREEN}{'='*70}{RESET}")
    print("💡 Enter any natural voice or text automation command, or 'exit' to quit.\n")

    while True:
        try:
            query = input(f"{BOLD}{YELLOW}🤖 ACTUS >> {RESET}").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting ACTUS. Goodbye!")
            break

        if not query:
            continue
        if query.lower() in ["exit", "quit", "q"]:
            print("Session ended.")
            break

        candidates = select_candidate_tools(query, tools, top_k=3)
        schema = [
            {"name": s["name"], "description": s["description"], "parameters": s["parameters"], "required": s.get("required", [])}
            for s in candidates
        ]

        print(f"\n{CYAN}🔍 Matched Candidate Tools ({len(candidates)}):{RESET}")
        for idx, c in enumerate(candidates, 1):
            print(f"   {idx}. {c['title']} (`{c['name']}`)")

        res = brain.ask(query, schema, max_new_tokens=250)
        action = res["action"]

        print(f"\n⚡ Response Time: {res['latency_ms']} ms")
        if not action:
            print(f"{RED}⚠️ Could not parse JSON output:{RESET} {res['raw_output']}")
            continue

        status = action.get("status", "success")
        selected = action.get("selected_tool")
        args = action.get("arguments", {})
        steps = action.get("pipeline_steps", [])
        ask_user = action.get("ask_user")

        if status == "unsupported":
            print(f"{RED}🚫 Unsupported Command:{RESET} {ask_user or 'No matching automation tool available for this request.'}")
        elif status == "needs_clarification":
            print(f"{YELLOW}💬 Clarification Needed:{RESET} {ask_user}")
        elif steps and len(steps) > 1:
            print(f"\n{BOLD}⛓️ Multi-Step Execution Pipeline ({len(steps)} Steps Detected):{RESET}")
            for s in steps:
                step_num = s.get("step", 1)
                s_tool = s.get("tool")
                s_args = s.get("arguments", {})
                print(f"\n{BOLD}{CYAN}▶ Step {step_num}:{RESET} {GREEN}{s_tool}{RESET}")
                print(f"   {BLUE}📦 Extracted Arguments:{RESET} {json.dumps(s_args, ensure_ascii=False)}")
                execute_script(s_tool, s_args, tools)
        elif selected:
            print(f"{GREEN}🎯 Selected Tool:{RESET} {BOLD}{selected}{RESET}")
            print(f"{BLUE}📦 Extracted Arguments:{RESET} {json.dumps(args, ensure_ascii=False)}")
            print(f"\n{BOLD}🚀 Executing Action:{RESET}")
            execute_script(selected, args, tools)

        print("-" * 70 + "\n")


def main():
    parser = argparse.ArgumentParser(description="ACTUS CLI Dispatcher")
    parser.add_argument("--test", action="store_true", help="Run automated benchmark suite")
    parser.add_argument("--device", type=str, default=None, help="Inference device (cpu, mps, cuda)")
    args = parser.parse_args()

    tools = load_tools()
    brain = OfflineBrain(device=args.device)

    if args.test:
        run_benchmark(brain, tools)
    else:
        interactive_mode(brain, tools)


if __name__ == "__main__":
    main()
