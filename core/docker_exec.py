"""
core/docker_exec.py — Executes bash commands inside the Kali Linux Docker container.
"""

import subprocess
import time


def execute_cmd(cmd: str, timeout_seconds: int = 1800) -> str:
    """
    Execute a shell command and stream its output to the console in real time.
    Returns the full output (stdout + stderr) truncated to 5000 chars for LLM context.
    """
    print(f"\n[ATTENTIONZE EXECUTANDO] -> {cmd}")
    print("[SAÍDA]:")

    try:
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
        )

        full_output = []
        start_time = time.time()

        while True:
            if time.time() - start_time > timeout_seconds:
                process.kill()
                err = f"\n[ERROR] Command timed out after {timeout_seconds // 60} minutes."
                print(err)
                full_output.append(err)
                break

            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break

            if line:
                print(line, end="", flush=True)
                full_output.append(line)

        output = "".join(full_output)
        return output[:5000] if output.strip() else "Command executed successfully (no output)."

    except Exception as e:
        return f"[ERROR] Execution failed: {e}"
