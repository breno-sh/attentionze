"""
modules/network/03_service_fingerprint.py — Service & Version Fingerprinting
Reads ctx.open_ports, identifies service versions, writes to ctx.services.
"""

import re
from core.agent import Agent
from core.context import PipelineContext

METADATA = {"name": "Service Fingerprint", "description": "Identify exact service versions on open ports.", "order": 3}

SYSTEM_PROMPT = """You are a service fingerprinting expert.

TASK: IDENTIFY THE EXACT SERVICE AND VERSION ON EACH OPEN PORT.

You will receive a list of hosts and their open ports. Run:
  nmap -sV -sC -O -p <PORTS> <HOST>

Report results exactly in this parseable format:
  SERVICE: 192.168.1.6:80 http apache 2.4.65
  SERVICE: 192.168.1.6:3306 mysql 8.0.45
  SERVICE: 192.168.1.25:22 ssh openssh 9.6p1

To run a command:
<COMMAND>
command here
</COMMAND>

After fingerprinting all hosts, write:
<FINAL_REPORT>
SERVICE: ip:port protocol name version
...
"""


def run(ctx: PipelineContext, **kwargs) -> str:
    # Build a compact scan target list from context
    if ctx.open_ports:
        scan_targets = []
        for ip, ports in ctx.open_ports.items():
            scan_targets.append(f"{ip} (ports: {','.join(str(p) for p in ports)})")
        target_desc = "\n".join(scan_targets)
    else:
        target_desc = ctx.target

    instructions_line = f"\nUser instructions: {ctx.instructions}" if ctx.instructions else ""

    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=5)
    report = agent.run(
        initial_message=(
            f"Fingerprint all services. Known findings:\n{ctx.summary()}\n"
            f"Targets:\n{target_desc}{instructions_line}"
        ),
        required_tools=["-sV"],
    )

    # Parse SERVICE: ip:port protocol name version
    for match in re.finditer(r"SERVICE:\s*([\d\.]+):(\d+)\s+(\S+)\s+(\S+)\s*(\S*)", report):
        ip, port, proto, svc, ver = match.groups()
        ctx.services.setdefault(ip, {})[port] = {
            "service": f"{svc} ({proto})", "version": ver
        }

    if ctx.services:
        print(f"[CTX] Saved services: {ctx.services}")

    return report
