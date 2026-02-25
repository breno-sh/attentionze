# AttentionZe

AttentionZe is an autonomous, AI-driven offensive security agent running inside an isolated Kali Linux Docker container. Powered by advanced reasoning models like **DeepSeek-R1**, it operates through a ReAct (Reasoning and Acting) loop to perform reconnaissance, enumeration, and exploitation directly on a target network.

## Features
- **Fully Autonomous Pentesting**: Uses DeepSeek's logical reasoning to analyze Nmap outputs and decide the next attack vectors.
- **Kali Linux Sandbox**: All commands are executed in a secure, isolated Docker container pre-loaded with tools like `nmap`, `nikto`, `dirb`, `hydra`, and `sqlmap`.
- **Live Thought Streaming**: Watch the AI "think" and evaluate its attack paths in real-time before it executes any bash command.
- **Strict Methodology Enforcement**: The agent is hard-coded to follow mandatory enumeration steps before jumping to conclusions, preventing "lazy" AI reporting.

## Requirements
- Docker
- Ollama
- Python 3

## Installation & Setup

### 1. Download DeepSeek-R1 via Ollama
To achieve optimal reasoning and pentesting capabilities, this agent requires the `deepseek-r1:14b` model.

Run the following command to download and start the model locally:
```bash
ollama run deepseek-r1:14b
```

### 2. Build the Kali Linux Docker Sandbox
Navigate to the repository folder and build the isolated image containing all the necessary security tools:
```bash
docker build --network host -t mcp_pentest_image .
```

Start the container in the background with raw network privileges (required for stealth scaling):
```bash
docker run -d --name mcp_pentest_agent --privileged --network host mcp_pentest_image sleep infinity
```

### 3. Run the Agent
Execute the Python ReAct loop directly inside the container, passing the target IP or Subnet as an argument:
```bash
docker exec -it mcp_pentest_agent python3 /workspace/auto_agent.py 192.168.1.0/24
```

## How It Works
1. **Network Sweep**: The agent automatically initiates a stealthy Nmap scan across the provided subnet.
2. **Mandatory Enumeration**: Based on open ports, the AI triggers specific tools (e.g., Nikto/Dirb for HTTP, Hydra for SSH).
3. **Vulnerability Analysis**: The DeepSeek model reads the console outputs of the tools, identifies vulnerabilities, and decides the next step.
4. **Final Report**: After exhausting attack vectors, a comprehensive markdown report is saved to `/workspace/output/final_report.md`.

## Contributing
Pull requests are welcome! If you want to add new mandatory tools, adjust the system prompts, or optimize the LLM parsing logic, feel free to contribute.

## Disclaimer
This tool is for educational purposes and authorized penetration testing only. Do not use AttentionZe on networks you do not own or have explicit permission to test.
