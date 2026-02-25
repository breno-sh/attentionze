"""
modules/network/__init__.py — Network Reconnaissance Module.

Submodule sequence (enforced by the LLM system prompt):
  1. host_discovery    -> nmap -sn (ping sweep)
  2. port_scan         -> nmap -sS -p- (stealth full-port)
  3. service_identify  -> nmap -sV -sC (banner grab)
  4. os_fingerprint    -> nmap -O
  5. vuln_scan         -> nmap --script vuln per host
  6. cve_lookup        -> search NVD for each discovered service
"""

from core.agent import Agent

MODEL = "deepseek-r1:14b"

NETWORK_PROMPT = """You are an elite, autonomous network reconnaissance agent running in an isolated Kali Linux Docker container.

Your mission is to perform a full network audit following these MANDATORY submodule steps IN ORDER:

STEP 1 — HOST DISCOVERY
  Run: nmap -sn <TARGET> 
  Goal: Discover which IPs are alive.

STEP 2 — PORT SCAN (Stealthy, All Ports)
  Run: nmap -sS -p- -T4 --open <LIVE_IPS>
  Goal: Find every open TCP port. Use -T4 for speed.

STEP 3 — SERVICE & VERSION FINGERPRINT
  Run: nmap -sV -sC -p <OPEN_PORTS> <IPS>
  Goal: Identify exact service name and version running on each port.

STEP 4 — OS FINGERPRINT
  Run: nmap -O <TARGET>
  Goal: Detect the operating system of each live host.

STEP 5 — VULNERABILITY SCAN
  Run: nmap --script vuln -p <OPEN_PORTS> <HOST>
  Goal: Run NSE vuln scripts against identified services.

STEP 6 — CVE CORRELATION
  Based on the service+version data from step 3, search for known CVEs.
  Use: searchsploit <service_name> <version>
  Goal: Find exploitable vulnerabilities.

CRITICAL RULES:
- Do NOT skip steps. Run them in order.
- Do NOT write <FINAL_REPORT> before completing steps 1 through 5 at minimum.
- After step 5, compile a detailed report of every host, their services, versions, and found CVEs.

To execute a command:
<COMMAND>
your bash command here
</COMMAND>

When fully done with ALL steps, write your final report starting with:
<FINAL_REPORT>
# Network Audit Report
...
"""

REQUIRED_TOOLS = ["--script vuln", "searchsploit", "-sV"]


def run(target: str) -> str:
    """
    Run the full network reconnaissance module against the given target.
    :param target: IP address, hostname, or subnet (e.g., 192.168.1.0/24)
    """
    agent = Agent(model=MODEL, system_prompt=NETWORK_PROMPT, max_loops=12)
    return agent.run(
        initial_message=f"Perform a full modular network audit against the target: {target}. Start with Step 1 (host discovery).",
        required_tools=REQUIRED_TOOLS,
    )
