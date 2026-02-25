"""
modules/network/04_vuln_scan.py

Submodule: Vulnerability Scan + CVE Correlation
Runs NSE vuln scripts and correlates found services against known exploits in searchsploit.
"""

from core.agent import Agent

METADATA = {
    "name": "Vulnerability Scan & CVE Lookup",
    "description": "Runs nmap --script vuln and searchsploit to find exploitable vulnerabilities.",
    "order": 4,
}

REQUIRED_BEFORE_REPORT = True

SYSTEM_PROMPT = """You are a network vulnerability analyst.

Your task is to find real, exploitable vulnerabilities in the target system using two mandatory techniques.

TECHNIQUE 1 — NSE VULNERABILITY SCRIPTS
  Run: nmap --script vuln <TARGET>
  Run: nmap --script "vuln and not brute" -p <OPEN_PORTS> <TARGET>
  Goal: Run Nmap's built-in vulnerability detection scripts. Note every CVE they flag.

TECHNIQUE 2 — CVE & EXPLOIT CORRELATION (for each service found)
  For EACH service and version discovered, run:
  searchsploit <service_name> <version>
  Examples:
    searchsploit openssh 9.6
    searchsploit apache 2.4.65
    searchsploit mysql 8.0
  Goal: Find public exploits, PoCs, and their Exploit-DB IDs.

Rules:
- You MUST run searchsploit for every major service found.
- Include CVE numbers, CVSS scores (if mentioned), and exploit-db links in your report.
- Rate each finding: Critical / High / Medium / Low.

To execute a command:
<COMMAND>
your bash command here
</COMMAND>

When done finding and correlating ALL vulnerabilities, write:
<FINAL_REPORT>
## Vulnerability & CVE Report

### Critical Findings
...

### High Findings
...
"""


def run(target: str, **kwargs) -> str:
    agent = Agent(model="deepseek-r1:14b", system_prompt=SYSTEM_PROMPT, max_loops=6)
    return agent.run(
        initial_message=f"Run vulnerability scans and CVE correlation against: {target}",
        required_tools=["--script vuln", "searchsploit"],
    )
