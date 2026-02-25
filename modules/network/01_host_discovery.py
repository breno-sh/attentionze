"""
modules/network/01_host_discovery.py

Submodule: Host Discovery (Ping Sweep)
Identifies which hosts are alive on the target subnet before running heavier scans.
"""

from core.agent import Agent

METADATA = {
    "name": "Host Discovery",
    "description": "Ping sweep with nmap -sn to find alive hosts in the subnet.",
    "order": 1,
}

REQUIRED_BEFORE_REPORT = False  # This is an early step, no blocking needed.

SYSTEM_PROMPT = """You are a network reconnaissance agent specializing in host discovery.

Your ONLY task right now is to discover which hosts are alive in the provided subnet.

STEP: HOST DISCOVERY
  Run: nmap -sn <TARGET>
  Also run: nmap -sn -PE -PP -PS21,22,80,443 <TARGET>
  Goal: Find all live IP addresses. Report the list clearly.

Rules:
- Run nmap twice with different probe methods to maximize discovery.
- Do NOT run port scans or vulnerability scans. That is a different submodule.
- After listing live hosts, write your final report.

To execute a command:
<COMMAND>
your bash command here
</COMMAND>

When done, write:
<FINAL_REPORT>
## Live Hosts Found
- 192.168.x.x
- ...
"""


def run(target: str, **kwargs) -> str:
    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=4)
    return agent.run(
        initial_message=f"Discover all alive hosts in the subnet: {target}",
    )
