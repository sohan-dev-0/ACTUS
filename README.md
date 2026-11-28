================================================================================
ACTUS: AUTONOMOUS CAUSAL TOOL-DISPATCH UNDERSTANDING SYSTEM
Offline 69M Trilingual Edge Small Language Model (SLM) for Real-Time Automation
Zero Cloud / Zero API Subscriptions / 100% Private Local Edge Execution
================================================================================

OVERVIEW
--------------------------------------------------------------------------------
ACTUS (Autonomous Causal Tool-dispatch Understanding System) is a high-performance,
edge-native Small Language Model (SLM) designed specifically for zero-cloud natural
language to executable action dispatching.

Trained from scratch on 39,727 gold-standard trilingual curriculum conversations across
English, natural Banglish, and native Bengali script, ACTUS understands complex, multi-step
user intents and maps them into deterministic, type-safe JSON action pipelines in under
1.5 seconds on standard edge CPUs and under 100 milliseconds on Apple Silicon GPUs.

Unlike heavy 7B-70B cloud models that require gigabytes of VRAM and active internet
connectivity, ACTUS operates with a tiny 73 MB dynamic INT8 quantized footprint, making it
directly deployable on Raspberry Pi, legacy laptops, robotics, and industrial hardware.


CORE SYSTEM ARCHITECTURE
--------------------------------------------------------------------------------
1. Parameter Scale: 69.16 Million parameters (12 Transformer Layers, 640 Hidden Dimension,
   10 Attention Heads, SwiGLU Intermediate Dimension 1920).
2. Quantization Engine: Dynamic PyTorch INT8 (qnnpack/fbgemm), reducing model memory footprint
   from 265.9 MB down to 73.69 MB (70.9 percent compression).
3. Rotary Positional Embeddings (RoPE): Full 2,048 sequence token context window.
4. Key-Value Caching (KV-Cache): Linear O(1) attention decoding per generated token,
   reducing inference latency on CPU from 20 seconds down to 800-1500 milliseconds.
5. Multilingual Tokenizer: Custom 8,192-vocab BPE tokenizer with dedicated Unicode
   subword allocations for Bengali script, Banglish phonetic nuances, and technical terms.
6. Execution Boundaries: Zero hallucination guardrails that automatically reject
   out-of-scope or physically impossible requests without cloud fallbacks.


THE 10 INCLUDED DEMO AUTOMATION SCRIPTS
--------------------------------------------------------------------------------
The project ships with 10 production-style execution scripts located in the scripts/ folder.
Each script simulates a real-world edge hardware or enterprise cloud operation:

1. scripts/generator_backup.py
   Domain: Industrial Automation & Power Grid Backup.
   Function: Engages Automatic Transfer Switches (ATS) and cranks emergency diesel generators.
   Arguments: --duration_minutes (int), --unit_id (str)

2. scripts/crop_drone.py
   Domain: Autonomous Agri-Robotics.
   Function: Dispatches GPS waypoint navigation and initiates automated crop spraying.
   Arguments: --plot_id (str), --chemical (str)

3. scripts/irrigation_pump.py
   Domain: Smart Agriculture & IoT.
   Function: Controls solenoid valves and water flow meters for drip irrigation zones.
   Arguments: --zone (str), --duration_minutes (int)

4. scripts/payment_gateway.py
   Domain: Digital Fintech & E-Commerce.
   Function: Issues authenticated instant customer refunds across digital payment channels (bKash, Nagad, Visa).
   Arguments: --order_id (str), --amount_bdt (float), --gateway (str)

5. scripts/ecom_order_tracker.py
   Domain: Logistics & Supply Chain.
   Function: Queries parcel dispatch status, airway bills, and courier delivery windows.
   Arguments: --tracking_id (str)

6. scripts/docker_control.py
   Domain: DevOps & Container Orchestration.
   Function: Manages Docker daemon container lifecycles (restart, stop, start).
   Arguments: --container_name (str), --action (str)

7. scripts/k8s_scaler.py
   Domain: Cloud Infrastructure Scaling.
   Function: Adjusts Kubernetes deployment replica counts to absorb real-time traffic spikes.
   Arguments: --deployment (str), --replicas (int)

8. scripts/db_backup.py
   Domain: Database Reliability Engineering.
   Function: Executes non-blocking binary snapshots of databases and archives them to S3.
   Arguments: --database (str), --retention_days (int)

9. scripts/firewall_blocker.py
   Domain: Cybersecurity & Threat Defense.
   Function: Injects real-time IPTABLES kernel rules to block hostile attacking IP addresses.
   Arguments: --ip_address (str), --duration_hours (int)

10. scripts/lock_screen.py
    Domain: Desktop Operating System Security.
    Function: Immediately invokes OS-level workstation lock screen to prevent physical tampering.
    Arguments: --lock (flag)


QUICKSTART GUIDE
--------------------------------------------------------------------------------
Step 1: Install Dependencies
ACTUS requires only standard PyTorch and Hugging Face Tokenizers. No external LLMs,
no OpenAI API keys, and no network dependencies.

   pip install -r requirements.txt

Step 2: Run Automated Benchmark Suite
Verify that all 6 trilingual test cases pass across latency and entity extraction benchmarks:

   python3 run_actus.py --test

Step 3: Launch the Interactive Edge Terminal
Start the interactive command loop to test natural language commands in real time:

   python3 run_actus.py

Example commands to try in the terminal:
- "attacking IP 198.51.100.75 firewall e 48 hours block koro and computer screen lock kore dao"
- "backup generator ta 20 minute er jonno chalu kore dao"
- "প্লট-০৪ এ আগে ড্রোন দিয়ে কীটনাশক স্প্রে করো"
- "billing-service container ta restart koro"
- "Process a bKash refund of 2500 BDT for order #ORD-99014"


HOW TO ADD YOUR OWN CUSTOM SCRIPTS AND REAL HARDWARE
--------------------------------------------------------------------------------
You can wire ACTUS to your own Arduino, Raspberry Pi GPIO, smart home lights, or custom
backend APIs in three simple steps without retraining the model:

Step 1: Write Your Python Script
Create a script in the scripts/ folder (e.g. scripts/my_smart_light.py):

   import argparse

   parser = argparse.ArgumentParser()
   parser.add_argument("--room", type=str, default="living_room")
   parser.add_argument("--brightness", type=int, default=100)
   args = parser.parse_args()

   # Insert your real hardware / API logic here:
   # e.g., arduino_serial.write(f"LIGHT:{args.room}:{args.brightness}".encode())
   print(f"Smart Light in {args.room} set to brightness {args.brightness}%")

Step 2: Register Your Tool in tools_config.json
Add an entry for your new tool in tools_config.json:

   {
     "name": "control_smart_light",
     "title": "Smart Home Light Controller",
     "description": "Adjusts brightness and power state of smart home bulbs",
     "parameters": {
       "room": "Target room name (e.g. bedroom, living_room)",
       "brightness": "Brightness level from 0 to 100 (integer)"
     },
     "required": ["room"],
     "script_path": "scripts/my_smart_light.py",
     "keywords": ["light", "bulb", "বাতি", "লাইট", "আলো", "brightness"]
   }

Step 3: Run and Test
Run python3 run_actus.py and say:
"ভাই বেডরুমের বাতিটা ৫০ পারসেন্ট ব্রাইটনেসে দাও"
ACTUS will automatically identify control_smart_light, parse room="bedroom",
brightness=50, and invoke your script.


DEVELOPER PYTHON API (EMBEDDING IN YOUR OWN PROJECTS)
--------------------------------------------------------------------------------
If you want to use the ACTUS brain inside your own standalone application, you only
need three files from this repository:
1. automation_brain_int8.pth
2. tokenizer.json
3. brain.py

Integration code:

   from brain import OfflineBrain

   brain = OfflineBrain()

   my_tools = [
       {
           "name": "generator_start_backup",
           "description": "Engages automatic transfer switch and starts emergency backup diesel generator.",
           "parameters": {"duration_minutes": "Run duration in minutes (int)", "unit_id": "Generator ID (str)"},
           "required": ["duration_minutes"]
       }
   ]

   result = brain.ask("backup generator ta 20 minute er jonno chalu kore dao", my_tools)
   print(result["action"])


BENCHMARK AND LATENCY SPECIFICATIONS
--------------------------------------------------------------------------------
1. Apple Silicon M-Series (MPS GPU Acceleration):
   Latency: 50 ms to 120 ms per query.
   Command: python3 run_actus.py --device mps

2. Modern Intel / AMD x86_64 Laptop (CPU INT8):
   Latency: 700 ms to 1,500 ms per query.
   Command: python3 run_actus.py

3. Raspberry Pi 4 / 5 (ARM Cortex-A76 CPU INT8):
   Latency: 1,200 ms to 2,200 ms per query.
   Memory Footprint: Approximately 420 MB RAM during inference.


PIPELINE CAPABILITIES AND ROADMAP
--------------------------------------------------------------------------------
Current Release (v1.0):
ACTUS currently natively supports single-action commands and 2-step sequential
execution pipelines (e.g., take database snapshot, then restart container; or spray
crop via drone, then start irrigation pump). In 2-step mode, ACTUS decomposes the
intent, extracts discrete parameters for each action, and triggers the corresponding
scripts sequentially.

Future Update (v2.0 Roadmap):
The upcoming release will expand the curriculum to support deep arbitrary N-step
task decomposition (3 to 10+ sequential scripts). Future updates will automatically:
1. Calculate the total number of scripts required to complete a complex user goal.
2. Dynamically resolve step dependencies and execution ordering (which script must
   run before or after which).
3. Pipe outputs and environment state between chained script steps.
4. Present a full step-by-step execution roadmap to the user before dispatching.


LICENSE AND CREDITS
--------------------------------------------------------------------------------
Built and open-sourced under the MIT License.
Architecture, training curriculum, and quantizations engineered by Sohan.
100% Offline, Privacy-Preserving Edge AI.
