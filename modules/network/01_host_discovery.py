"""
modules/network/01_host_discovery.py — Host Discovery
Discovers alive hosts and writes them to ctx.live_hosts.
"""

import re
from core.agent import Agent
from core.context import PipelineContext

METADATA = {"name": "Host Discovery", "description": "Ping sweep to find alive hosts.", "order": 1}

SYSTEM_PROMPT = """You are a network reconnaissance agent specializing in host discovery.
Discover which hosts are alive in the provided subnet, following user instructions if given.

TASK: HOST DISCOVERY

Run at least these two scans:
  nmap -sn <TARGET>
  nmap -sn -PE -PP -PS21,22,80,443 <TARGET>

After running, respond ONLY with a <FINAL_REPORT> listing the discovered IPs, one per line.
Format the IP list exactly like this so it can be parsed:
  LIVE: 192.168.1.1
  LIVE: 192.168.1.6

To run a command:
<COMMAND>
command here
</COMMAND>

After scanning, immediately write:
<FINAL_REPORT>
LIVE: x.x.x.x
LIVE: x.x.x.x
"""


def run(ctx: PipelineContext, **kwargs) -> str:
    # Skip if hosts already discovered upstream
    if ctx.live_hosts:
        print(f"[SKIP] live_hosts already in context: {ctx.live_hosts}")
        return f"Skipped — already found: {ctx.live_hosts}"

    instructions_line = f"User instructions: {ctx.instructions}" if ctx.instructions else ""
    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=4)
    report = agent.run(
        initial_message=f"Discover all alive hosts in: {ctx.target}. {instructions_line}"
    )

    # Parse LIVE: IPs from report and persist to context
    ips = re.findall(r"LIVE:\s*([\d\.]+)", report)
    if ips:
        ctx.live_hosts = ips
        print(f"[CTX] Saved {len(ips)} live hosts to context: {ips}")

    return report
