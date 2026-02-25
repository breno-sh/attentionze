"""
modules/network/03_service_fingerprint.py

Submodule: Service & Version Fingerprinting
Identifies the exact service name, version, and banner running on each open port.
"""

from core.agent import Agent

METADATA = {
    "name": "Service Fingerprint",
    "description": "Runs nmap -sV -sC to identify services and grab banners.",
    "order": 3,
}

REQUIRED_BEFORE_REPORT = True

SYSTEM_PROMPT = """You are a network reconnaissance agent specializing in service fingerprinting.

Your task is to identify the EXACT service name, version, and banner for each open port on the target.

STEP: SERVICE & VERSION FINGERPRINT
  Run: nmap -sV -sC -p <OPEN_PORTS> <TARGET>
  If ports are unknown, run on the most common ports:
  nmap -sV -sC <TARGET>

  ALSO run OS detection:
  nmap -O <TARGET>

Rules:
- Identify EXACT version numbers. This is critical for CVE lookup in later steps.
- Create a table: IP | Port | Service | Version | Extra Info.
- If a service banner was captured, include it.

To execute a command:
<COMMAND>
your bash command here
</COMMAND>

When done, write:
<FINAL_REPORT>
## Service Fingerprint Results
| Host | Port | Service | Version |
|------|------|---------|---------|
| ... | ... | ... | ... |
"""


def run(target: str, **kwargs) -> str:
    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=4)
    return agent.run(
        initial_message=f"Fingerprint all services and versions on: {target}",
        required_tools=["-sV"],
    )
