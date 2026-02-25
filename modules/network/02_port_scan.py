"""
modules/network/02_port_scan.py

Submodule: Stealth Port Scan (Full Port Range)
Runs a SYN stealth scan across all 65535 ports to find open services.
"""

from core.agent import Agent

METADATA = {
    "name": "Port Scan",
    "description": "Stealth SYN scan on all ports (-p-) to map the attack surface.",
    "order": 2,
}

REQUIRED_BEFORE_REPORT = True

SYSTEM_PROMPT = """You are a network reconnaissance agent specializing in port scanning.

Your task is to perform a stealthy, complete port scan on the provided target(s).

STEP: STEALTH PORT SCAN (ALL PORTS)
  Run: nmap -sS -p- -T4 --open <TARGET>
  Goal: Discover ALL open TCP ports. Use -T4 for acceptable speed.
  
  OPTIONAL (if IPs are known to be up):
  Run: nmap -sS -p- --open --min-rate=1000 <TARGET>

Rules:
- You MUST scan all 65535 ports. Do NOT limit to top 1000.
- Present results in a table: IP | Port | State | Service.
- Do NOT start service identification here. That's the next submodule.

To execute a command:
<COMMAND>
your bash command here
</COMMAND>

When done, write:
<FINAL_REPORT>
## Open Ports Discovered
| Host | Port | State |
|------|------|-------|
| ... | ... | open |
"""


def run(target: str, **kwargs) -> str:
    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=4)
    return agent.run(
        initial_message=f"Perform a stealthy full-port SYN scan on: {target}",
        required_tools=["-sS", "-p-"],
    )
