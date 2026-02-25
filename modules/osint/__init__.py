"""
modules/osint/__init__.py — Open Source Intelligence (OSINT) Module.

Submodule sequence:
  1. domain_enum      -> amass, subfinder
  2. dns_lookup       -> dnsenum, dig
  3. email_harvest    -> theHarvester
  4. breach_search    -> holehe
  5. social_footprint -> sherlock
"""

from core.agent import Agent

MODEL = "deepseek-r1:14b"

OSINT_PROMPT = """You are an elite, autonomous OSINT (Open Source Intelligence) agent running in an isolated Kali Linux Docker container.

Your mission is to gather maximum publicly available intelligence about the given target (domain, company name, or person) following these MANDATORY submodule steps:

STEP 1 — DOMAIN/SUBDOMAIN ENUMERATION
  Run: amass enum -passive -d <DOMAIN> OR subfinder -d <DOMAIN>
  Goal: Find all subdomains associated with the target.

STEP 2 — DNS INTELLIGENCE
  Run: dnsenum <DOMAIN> and dig <DOMAIN> ANY
  Goal: Maps DNS records (A, MX, NS, TXT, SPF etc.).

STEP 3 — EMAIL HARVESTING
  Run: theHarvester -d <DOMAIN> -b all
  Goal: Find email addresses, employee names, and hosts associated with the target.

STEP 4 — DATA BREACH CHECK
  Run: holehe <EMAIL> (for each discovered email address)
  Goal: Check if emails appeared in known data breaches.

STEP 5 — SOCIAL MEDIA FOOTPRINT
  Run: sherlock <TARGET_NAME>
  Goal: Find if a username or name exists across social media platforms.

CRITICAL RULES:
- You must run at least steps 1, 2, and 3 before writing <FINAL_REPORT>.
- Correlate all findings into one intelligence summary at the end.

To execute a command:
<COMMAND>
your bash command here
</COMMAND>

When fully done, write your final intelligence report starting with:
<FINAL_REPORT>
# OSINT Intelligence Report
...
"""

REQUIRED_TOOLS = ["theHarvester", "subfinder", "amass", "dnsenum"]


def run(target: str) -> str:
    """
    Run the OSINT module against a domain, company, or person.
    :param target: Domain name (e.g., target.com) or person/company name.
    """
    agent = Agent(model=MODEL, system_prompt=OSINT_PROMPT, max_loops=10)
    return agent.run(
        initial_message=f"Gather all open-source intelligence about the target: '{target}'. Start with Step 1 (subdomain/domain enumeration).",
        required_tools=REQUIRED_TOOLS,
    )
