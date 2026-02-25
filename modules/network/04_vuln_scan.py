"""
modules/network/04_vuln_scan.py — Vulnerability Scan & CVE Correlation
Reads ctx.services and ctx.open_ports; writes findings to ctx.vulnerabilities.
"""

import re
from core.agent import Agent
from core.context import PipelineContext

METADATA = {"name": "Vulnerability Scan & CVE Lookup", "description": "NSE vuln scripts + searchsploit per service.", "order": 4}

SYSTEM_PROMPT = """You are a vulnerability analyst.

TASK: Find exploitable vulnerabilities using BOTH techniques below.

TECHNIQUE 1 — NSE VULNERABILITY SCRIPTS
  nmap --script vuln -p <PORTS> <HOST>

TECHNIQUE 2 — CVE CORRELATION (for EACH service/version found)
  searchsploit <service> <version>
  (e.g.: searchsploit openssh 9.6, searchsploit apache 2.4.65, searchsploit mysql 8.0)

Report each finding like this so it can be parsed:
  VULN: 192.168.1.6:3306 mysql 8.0 CVE-2021-3569 HIGH "Unauth remote code execution"
  VULN: 192.168.1.25:22 openssh 9.6 CVE-2023-38408 CRITICAL "Agent key exploitation"

To run a command:
<COMMAND>
command here
</COMMAND>

After checking all services, write:
<FINAL_REPORT>
## Vulnerability Report

### CRITICAL
...

### HIGH
...
VULN: ip:port service version CVE SEVERITY "description"
"""


def run(ctx: PipelineContext, **kwargs) -> str:
    instructions_line = f"\nUser instructions: {ctx.instructions}" if ctx.instructions else ""

    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=8)
    report = agent.run(
        initial_message=(
            f"Run vuln scans and CVE correlation. All known findings:\n{ctx.summary()}"
            f"{instructions_line}"
        ),
        required_tools=["--script vuln", "searchsploit"],
    )

    # Parse VULN: lines and save to ctx.vulnerabilities
    for match in re.finditer(
        r"VULN:\s*([\d\.]+):(\d+)\s+(\S+)\s+(\S+)\s+(CVE-[\S]+)\s+(\S+)\s+\"([^\"]+)\"",
        report
    ):
        ip, port, svc, ver, cve, severity, desc = match.groups()
        ctx.vulnerabilities.append({
            "host": ip, "port": port, "service": svc,
            "version": ver, "cve": cve, "severity": severity, "description": desc
        })

    if ctx.vulnerabilities:
        print(f"[CTX] Found {len(ctx.vulnerabilities)} vulnerabilities.")

    return report
