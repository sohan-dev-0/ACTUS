"""
ACTUS Quickstart — Minimal 10-Line Integration Example.
Demonstrates how any developer can integrate the 69M Offline Brain into custom code.
"""

from brain import OfflineBrain

# 1. Initialize the Offline Brain (Zero Cloud, Zero API Keys)
brain = OfflineBrain()

# 2. Define any custom tools / functions you want to automate
my_tools = [
    {
        "name": "generator_start_backup",
        "description": "Engages automatic transfer switch and starts emergency backup diesel generator.",
        "parameters": {"duration_minutes": "Run duration in minutes (int)", "unit_id": "Generator ID (str)"},
        "required": ["duration_minutes"]
    },
    {
        "name": "docker_restart_container",
        "description": "Restarts or cycles Docker service containers",
        "parameters": {"container_name": "Target container name (str)", "action": "restart / stop"}
    }
]

# 3. Ask anything in Bengali, Banglish, or English
query = "backup generator ta 20 minute er jonno chalu kore dao"
result = brain.ask(query, my_tools)

print(f"\nUser Query:      {result['query']}")
print(f"Latency:         {result['latency_ms']} ms")
print(f"Selected Tool:   {result['action'].get('selected_tool')}")
print(f"Extracted Args:  {result['action'].get('arguments')}")
