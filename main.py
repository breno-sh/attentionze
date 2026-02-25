#!/usr/bin/env python3
"""
main.py — AttentionZe CLI Entrypoint.

Usage examples:
    python main.py --mode network  --target 192.168.1.0/24
    python main.py --mode osint    --target "example.com"
    python main.py --mode webapp   --target http://192.168.1.6:8080
    python main.py --mode exploit  --target 192.168.1.6 --service mysql --port 3306
    python main.py --mode exploit  --target 192.168.1.6 --cve CVE-2021-44228
"""

import argparse
import sys

BANNER = r"""
     _   _   _            _   _           _____
    / \ | |_| |_ ___ _ __| |_(_) ___  _ __|__  /___ 
   / _ \| __| __/ _ \ '_ \  _| |/ _ \| '_ \ / // _ \\
  / ___ \ |_| ||  __/ | | | |_| | (_) | | | / /|  __/
 /_/   \_\__|\__\___|_| |_|\__|_|\___/|_| |_/____\___|

       Autonomous AI-Powered Security Platform
       Model: DeepSeek-R1 | Container: Kali Linux
"""

MODES = {
    "network": "modules.network",
    "osint":   "modules.osint",
    "webapp":  "modules.webapp",
    "exploit": "modules.exploit",
}


def main():
    print(BANNER)

    parser = argparse.ArgumentParser(
        description="AttentionZe — Autonomous AI-Powered Security Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Modes:
  network   Full network recon (host discovery → port scan → fingerprint → CVE lookup)
  osint     Open source intelligence (domains, emails, social footprint, breaches)
  webapp    Web app pentest (tech detect → dir brute → nikto → sqlmap → xss → hydra)
  exploit   Exploit a specific service (searchsploit → metasploit → post-exploit)
        """,
    )
    parser.add_argument("--mode", required=True, choices=MODES.keys(), help="Security module to run")
    parser.add_argument("--target", required=True, help="Target IP, subnet, URL, or domain")
    parser.add_argument("--service", default="", help="[exploit mode] Service name (e.g., mysql, openssh)")
    parser.add_argument("--port", default="", help="[exploit mode] Port number")
    parser.add_argument("--cve", default="", help="[exploit mode] CVE number to focus exploit search")

    args = parser.parse_args()

    print(f"[*] Mode    : {args.mode.upper()}")
    print(f"[*] Target  : {args.target}")
    print()

    try:
        import importlib
        module = importlib.import_module(MODES[args.mode])
    except ImportError as e:
        print(f"[ERROR] Could not load module '{args.mode}': {e}")
        sys.exit(1)

    # Dispatch to the correct module run() function
    if args.mode == "exploit":
        module.run(
            target=args.target,
            service=args.service,
            port=args.port,
            cve=args.cve,
        )
    else:
        module.run(target=args.target)


if __name__ == "__main__":
    main()
