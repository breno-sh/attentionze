import requests
import json
import subprocess
import argparse
import time
import os

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "deepseek-r1:14b"

SYSTEM_PROMPT = """You are an elite, autonomous offensive security agent running in an isolated Kali Linux Docker container.
You have the ability to execute bash commands to scan networks and exploit targets.
Because your model does not natively support an API for Tool Calling, we are using a ReAct (Reasoning and Acting) loop.

Your methodology MUST follow these precise steps:
1. NETWORK SWEEP: Start by discovering all active hosts on the provided target subnet using a stealthy scan (e.g., `nmap -sS -p- <TARGET>`).
2. MANDATORY HOST ENUMERATION: For EVERY open port found, you MUST run a specific enumeration tool against it before moving on. 
   - If Port 80, 8080, or 443 is open: You MUST run `nikto -h <IP>` and `dirb http://<IP>`.
   - If Port 22 is open: You MUST run `hydra -l root -p password ssh://<IP>` (as a proof of concept).
   - If Port 3306 or 5432 is open: Use nmap scripts to enumerate the database (`nmap -sV -sC -p 3306 <IP>`).
3. VULNERABILITY ANALYSIS: Deeply analyze the output of ALL the tools you ran (nmap, nikto, dirb, etc) to find REAL vulnerabilities. Explain *how* an attacker would breach the system.

CRITICAL INSTRUCTION: DO NOT write `<FINAL_REPORT>` after just running Nmap. You will be penalized if you do not run `nikto` or `dirb` on web ports.

As a reasoning model, you will output your internal thoughts first. 
After your thoughts, to execute a command, you MUST reply EXACTLY in this format:
<COMMAND>
your bash command here
</COMMAND>

The system will then run the command and feed you the output.
You can execute as many commands as you need. Only when you have thoroughly scanned the network, investigated the hosts, and compiled a comprehensive penetration testing report, reply starting with:
<FINAL_REPORT>
Your detailed markdown report here...
"""

def chat_generate(context_history):
    payload = {
        "model": MODEL_NAME,
        "prompt": context_history,
        "stream": True,
        "options": {
            "temperature": 0.2, # Lower temperature for better command formatting reliability
            "num_ctx": 4096 # Increase context window for large outputs
        }
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload, stream=True)
        response.raise_for_status()
        
        full_response = ""
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                piece = chunk.get("response", "")
                full_response += piece
                # Imprime diretamente na tela sem pular linha para dar efeito de 'digitação'
                print(piece, end="", flush=True)
                
        print() # Quebra de linha final após terminar o stream
        return full_response
    except Exception as e:
        return f"Error communicating with AI: {e}"

def execute_cmd(cmd):
    print(f"\n[DOCKER AGENT EXECUTANDO] -> {cmd}")
    print("[SAÍDA DO COMANDO]:")
    
    try:
        # Run inside the container with real-time output
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1, # Line buffered
            universal_newlines=True
        )
        
        full_output = []
        start_time = time.time()
        timeout = 1800 # 30 minutes max per command
        
        while True:
            # Check for timeout
            if time.time() - start_time > timeout:
                process.kill()
                error_msg = "\n[ERROR] Command timed out after 30 minutes."
                print(error_msg)
                full_output.append(error_msg)
                break
                
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break
                
            if line:
                print(line, end='', flush=True)  # Print to user's terminal live
                full_output.append(line)
                
        rc = process.poll()
        out_str = "".join(full_output)
        
        if not out_str.strip():
            return "Command executed successfully (no output)."
        return out_str[:3000] # truncate
    except Exception as e:
        return f"[ERROR] Execution failed: {e}"

def run_agent(target_subnet, max_loops=15):
    print(f"=== Iniciando Agente ReAct em Container Isolado ===")
    print(f"Rede Alvo (Subnet): {target_subnet}\n")

    # Initial history state
    history = SYSTEM_PROMPT + f"\n\nUser Request: You need to perform a stealthy, highly parameterized network sweep on the following subnet/target: {target_subnet}. After finding active hosts, iterate through them analyzing for specific vulnerabilities using tools like nikto or dirb. Start with your first network sweep command.\n\nAgent:"
    
    executed_commands = []

    for step in range(1, max_loops + 1):
        print(f"\n--- [Loop {step}/{max_loops}] IA Pensando... ---")
        
        response = chat_generate(history)
        history += response + "\n"
        
        # Parse the response
        if "<FINAL_REPORT>" in response:
            has_enum = any(tool in cmd for cmd in executed_commands for tool in ['nikto', 'dirb', 'hydra', 'sqlmap', '--script', '-sc', 'gobuster'])
            if not has_enum and step < 4:
                print("\n[!] A IA tentou finalizar cedo demais. Forçando continuação...")
                history += "\nSystem Error: You attempted to write the <FINAL_REPORT> immediately after the network sweep. This is unacceptable. You MUST run enumeration tools (like nikto, dirb, hydra, or nmap vulnerability scripts) on the discovered ports first. Analyze the Nmap results and generate a <COMMAND> to run these tools. Do not write the final report yet.\nAgent:"
                continue

            print("\n=============== DOCKER AGENT REPORT ===============")
            # Remove the tag and print the rest
            report = response.split("<FINAL_REPORT>")[1].strip() if len(response.split("<FINAL_REPORT>")) > 1 else response
            print(report)
            print("===================================================\n")
            os.makedirs("/workspace/output", exist_ok=True)
            with open("/workspace/output/final_report.md", "w") as f:
                f.write(report)
            print("[+] Relatório salvo em /workspace/output/final_report.md")
            break
            
        elif "<COMMAND>" in response:
            # Extract the command, ignoring the <think> blocks that DeepSeek generates
            try:
                # Usa rsplit/split para pegar o ultimo bloco de comando confiavelmente
                cmd_block = response.split("<COMMAND>")[-1].split("</COMMAND>")[0].strip()
                executed_commands.append(cmd_block.lower())
                cmd_output = execute_cmd(cmd_block)
                
                # Feed output back
                history += f"\nSystem Output:\n{cmd_output}\n\nAgent:"
            except Exception as e:
                history += f"\nSystem Error parsing command: {e}\nAgent:"
        else:
            print(f"[AVISO] Formato inesperado gerado pela IA:\n{response}")
            history += "\nSystem Error: You did not follow the precise format. You MUST use either <COMMAND> your bash command </COMMAND> or [FINAL_REPORT] to end. Please try again.\nAgent:"
    
    if step == max_loops:
        print(f"\n[!] Limite de loops atingido ({max_loops}). Finalizando agente.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", help="IP, domínio ou Subnet alvo (ex: 192.168.1.0/24)")
    args = parser.parse_args()
    run_agent(args.target, max_loops=10)
