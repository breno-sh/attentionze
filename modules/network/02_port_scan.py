"""
modules/network/02_port_scan.py — Stealth Port Scan
Reads ctx.live_hosts (from step 1) and writes open ports to ctx.open_ports.
"""

import re
from core.agent import Agent
from core.context import PipelineContext

METADATA = {"name": "Port Scan", "description": "SYN stealth scan on all ports.", "order": 2}

SYSTEM_PROMPT = """You are a network port scanning agent.

TASK: STEALTH FULL-PORT SCAN

You will receive a list of known live hosts. Scan ALL 65535 TCP ports on them.

Mandatory commands:
  nmap -sS -p- -T4 --open <HOSTS>

Report results exactly like this so they can be parsed:
  PORT: 192.168.1.6:80
  PORT: 192.168.1.6:3306
  PORT: 192.168.1.25:22

To run a command:
<COMMAND>
command here
</COMMAND>

After scanning, write:
<FINAL_REPORT>
PORT: x.x.x.x:NNN
PORT: x.x.x.x:NNN
"""


def run(ctx: PipelineContext, **kwargs) -> str:
    # Use known live hosts from ctx; fallback to full target
    hosts = " ".join(ctx.live_hosts) if ctx.live_hosts else ctx.target

    # Build instruction from context + natural language
    instructions_line = f"\nUser instructions: {ctx.instructions}" if ctx.instructions else ""

    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=4)
    report = agent.run(
        initial_message=(
            f"Scan all ports on: {hosts}.{instructions_line}\n"
            f"Context: {ctx.summary()}"
        ),
        required_tools=["-p-"],
    )

    # Parse PORT: IP:port lines and persist to ctx.open_ports
    for match in re.finditer(r"PORT:\s*([\d\.]+):(\d+)", report):
        ip, port = match.group(1), int(match.group(2))
        ctx.open_ports.setdefault(ip, []).append(port)

    if ctx.open_ports:
        print(f"[CTX] Saved open_ports: {ctx.open_ports}")

    return report
