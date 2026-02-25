"""
core/context.py — Pipeline Context

Carries data discovered across submodules so each step can build on the previous.
Each submodule can READ from the context and WRITE new findings to it.

Example lifecycle:
  01_host_discovery  → writes ctx.live_hosts = ["192.168.1.6", "192.168.1.25"]
  02_port_scan       → reads  ctx.live_hosts, writes ctx.open_ports = {...}
  03_service_fingerprint → reads ctx.open_ports, writes ctx.services = {...}
  04_vuln_scan       → reads ctx.services, writes ctx.vulnerabilities = [...]
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PipelineContext:
    """
    Shared state passed between every submodule in a pipeline run.
    
    Fields are populated progressively as submodules complete.
    Submodules should check if a field is populated before re-running scans.
    """

    # Original target provided by the user (IP, subnet, URL, domain, etc.)
    target: str = ""

    # Free-form natural language instructions from the user
    instructions: str = ""

    # ─── Network ────────────────────────────────────────────────────────────
    # List of live host IPs discovered by host_discovery
    live_hosts: list[str] = field(default_factory=list)

    # Dict mapping host IP -> list of open port numbers
    open_ports: dict[str, list[int]] = field(default_factory=dict)

    # Dict mapping host IP -> {port: {"service": str, "version": str, "banner": str}}
    services: dict[str, dict] = field(default_factory=dict)

    # List of vulnerability dicts: {"host", "port", "service", "cve", "severity", "description"}
    vulnerabilities: list[dict] = field(default_factory=list)

    # ─── OSINT ──────────────────────────────────────────────────────────────
    subdomains: list[str] = field(default_factory=list)
    emails: list[str] = field(default_factory=list)
    dns_records: dict[str, Any] = field(default_factory=dict)

    # ─── Webapp ─────────────────────────────────────────────────────────────
    tech_stack: list[str] = field(default_factory=list)
    directories: list[str] = field(default_factory=list)

    # ─── Generic KV store for custom submodule data ─────────────────────────
    extra: dict[str, Any] = field(default_factory=dict)

    # ─── Submodule outputs (raw text reports for final aggregation) ──────────
    reports: dict[str, str] = field(default_factory=dict)

    def summary(self) -> str:
        """
        Generates a brief text summary of discovered data.
        This is injected into each submodule's initial message so the AI 
        knows what was already found without re-scanning.
        """
        lines = [f"Target: {self.target}"]

        if self.live_hosts:
            lines.append(f"Live Hosts ({len(self.live_hosts)}): {', '.join(self.live_hosts)}")

        if self.open_ports:
            for ip, ports in self.open_ports.items():
                lines.append(f"Open Ports on {ip}: {', '.join(str(p) for p in ports)}")

        if self.services:
            for ip, port_map in self.services.items():
                for port, info in port_map.items():
                    svc = info.get("service", "?")
                    ver = info.get("version", "?")
                    lines.append(f"Service on {ip}:{port} → {svc} {ver}")

        if self.vulnerabilities:
            lines.append(f"Known Vulnerabilities Found: {len(self.vulnerabilities)}")

        if self.instructions:
            lines.append(f"\nUser Instructions: {self.instructions}")

        return "\n".join(lines)
