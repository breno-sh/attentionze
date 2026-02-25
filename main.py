#!/usr/bin/env python3
"""
main.py — AttentionZe CLI Entrypoint.

Modes and submodules are AUTO-DISCOVERED from the modules/ directory.
To add a new mode: create a folder under modules/ with .py files.
To add a new submodule: drop a .py file into an existing mode folder.

Each .py file must define:
  METADATA = {"name": str, "description": str, "order": int}
  def run(target: str) -> str

Usage examples:
    python main.py --mode network  --target 192.168.1.0/24
    python main.py --mode osint    --target "example.com"
    python main.py --mode webapp   --target http://192.168.1.6:8080
    python main.py --mode exploit  --target 192.168.1.6 --service mysql --port 3306
    python main.py --list                        # List all discovered modes
    python main.py --list --mode network         # List submodules of 'network'
"""

import argparse
import sys
from core.loader import discover_modes, get_mode_metadata, run_mode

BANNER = r"""
     _   _   _            _   _           _____
    / \ | |_| |_ ___ _ __| |_(_) ___  _ __|__  /___ 
   / _ \| __| __/ _ \ '_ \  _| |/ _ \| '_ \ / // _ \
  / ___ \ |_| ||  __/ | | | |_| | (_) | | | / /|  __/
 /_/   \_\__|\__\___|_| |_|\__|_|\___/|_| |_/____\___|

       Autonomous AI-Powered Security Platform
       Model: DeepSeek-R1 | Container: Kali Linux
"""


def print_modules_list(mode: str | None = None):
    """List discovered modes or submodules for a specific mode."""
    modes = discover_modes()

    if mode:
        if mode not in modes:
            print(f"[ERROR] Mode '{mode}' not found.")
            sys.exit(1)
        print(f"\n[Submodules in '{mode}' mode]")
        for meta in get_mode_metadata(mode):
            print(f"  {meta['order']:2d}. {meta['name']:<30} — {meta['description']}")
    else:
        print("\n[Discovered Modes]")
        for m, subs in modes.items():
            print(f"  {'--mode ' + m:<20} ({len(subs)} submodule(s): {', '.join(subs)})")
    print()


def main():
    print(BANNER)

    # Auto-discover available modes
    available_modes = list(discover_modes().keys())

    parser = argparse.ArgumentParser(
        description="AttentionZe — Autonomous AI-Powered Security Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--mode", choices=available_modes, help="Security module to run (auto-discovered)")
    parser.add_argument("--target", help="Target IP, subnet, URL, or domain")
    parser.add_argument("--instructions", default="", help="Natural language instructions (e.g. 'scan ports 80-443 only in stealth')")
    parser.add_argument("--service", default="", help="[exploit] Service name (e.g., mysql, openssh)")
    parser.add_argument("--port", default="", help="[exploit] Port number")
    parser.add_argument("--cve", default="", help="[exploit] CVE number to focus search")
    parser.add_argument("--list", action="store_true", help="List all discovered modes/submodules")
    parser.add_argument("--submodule", default=None, help="Run a SINGLE submodule only (e.g., 01_host_discovery)")

    args = parser.parse_args()

    # ──────────────────────────── --list ────────────────────────────
    if args.list:
        print_modules_list(mode=args.mode)
        sys.exit(0)

    # ──────────────────────────── validation ────────────────────────
    if not args.mode:
        parser.print_help()
        print(f"\n[!] Available modes: {', '.join(available_modes)}")
        sys.exit(1)

    if not args.target:
        print("[ERROR] --target is required.")
        sys.exit(1)

    print(f"[*] Mode    : {args.mode.upper()}")
    print(f"[*] Target  : {args.target}")
    if args.submodule:
        print(f"[*] Submodule : {args.submodule}")
    print()

    # ──────────────────────────── run ───────────────────────────────
    if args.submodule:
        # Run a single submodule
        from core.loader import load_submodule
        mod = load_submodule(args.mode, args.submodule)
        if not hasattr(mod, "run"):
            print(f"[ERROR] '{args.submodule}' has no run() function.")
            sys.exit(1)
        mod.run(target=args.target, service=args.service, port=args.port, cve=args.cve)
    else:
        # Run all submodules in order
        run_mode(
            mode=args.mode,
            target=args.target,
            service=args.service,
            port=args.port,
            cve=args.cve,
        )


if __name__ == "__main__":
    main()
