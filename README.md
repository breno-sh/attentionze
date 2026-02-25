# AttentionZe

**AttentionZe** is a modular, autonomous AI-powered offensive security platform. It uses reasoning models running locally via [Ollama](https://ollama.com) as an "AI brain" inside an isolated Kali Linux Docker container, executing real security tools automatically through a ReAct (Reason → Act → Analyze) loop.

## Architecture

```
attentionze/
├── core/                   # Shared engine (LLM, Docker executor, parser, ReAct loop)
├── modules/
│   ├── network/            # Network recon: host discovery → port scan → fingerprint → CVE
│   ├── osint/              # Intel gathering: subdomains, DNS, emails, breaches, social
│   ├── webapp/             # Web pentest: tech detect → dir brute → nikto → sqlmap → xss
│   └── exploit/            # Exploitation: searchsploit → metasploit → post-exploit
├── main.py                 # CLI entrypoint
└── Dockerfile              # Kali Linux container with all offensive tools
```

## Requirements
- Docker
- Ollama
- Python 3.10+

## Setup

### 1. Install the AI Reasoning Model (DeepSeek-R1)
```bash
ollama run deepseek-r1:14b
```

### 2. Build the Kali Linux Sandbox
```bash
docker build --network host -t mcp_pentest_image .
docker run -d --name mcp_pentest_agent --privileged --network host mcp_pentest_image sleep infinity
```

### 3. Run a Module
All commands are executed inside the container:

```bash
# Full network reconnaissance of a subnet
docker exec -it mcp_pentest_agent python3 /workspace/main.py --mode network --target 192.168.1.0/24

# OSINT against a domain
docker exec -it mcp_pentest_agent python3 /workspace/main.py --mode osint --target example.com

# Web application pentest
docker exec -it mcp_pentest_agent python3 /workspace/main.py --mode webapp --target http://192.168.1.6:8080

# Exploit a specific service
docker exec -it mcp_pentest_agent python3 /workspace/main.py --mode exploit --target 192.168.1.6 --service mysql --port 3306
```

## How It Works

1. `main.py` dispatches to the selected module based on `--mode`.
2. The module injects a **specialized system prompt** with a mandatory step-by-step attack methodology.
3. The `core/agent.py` ReAct loop sends the prompt to DeepSeek-R1 via Ollama.
4. The AI responds in one of two formats: `<COMMAND>` (runs a bash tool) or `<FINAL_REPORT>` (done).
5. The Python supervisor intercepts responses, executes commands in the Kali container, and feeds the output back to the AI.
6. The final report is saved to `/workspace/output/final_report.md`.

## Contributing

Each module is fully independent — contributors can work in parallel:

| Area | Module | Path |
|------|--------|------|
| Network Recon | `network` | `modules/network/__init__.py` |
| OSINT | `osint` | `modules/osint/__init__.py` |
| Web Pentesting | `webapp` | `modules/webapp/__init__.py` |
| Exploitation | `exploit` | `modules/exploit/__init__.py` |

To add a new module, create a folder under `modules/` with an `__init__.py` that exposes a `run(target: str)` function. Register it in `main.py`.

## Disclaimer
For authorized security research and educational purposes only. Do not test systems you don't own or have explicit written permission to audit.
