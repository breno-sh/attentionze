"""
core/agent.py — The core ReAct loop engine.
All modules instantiate Agent with their own system prompt and tool list.
"""

import os
from core.llm import chat_generate
from core.docker_exec import execute_cmd
from core.parser import extract_command, extract_final_report


class Agent:
    """
    A generic ReAct (Reason + Act) loop.
    
    Usage:
        agent = Agent(model="deepseek-r1:14b", system_prompt=PROMPT, max_loops=10)
        report = agent.run(initial_message="Scan 192.168.1.0/24")
    """

    def __init__(self, model: str, system_prompt: str, max_loops: int = 10):
        self.model = model
        self.system_prompt = system_prompt
        self.max_loops = max_loops
        self.executed_commands: list[str] = []

    def run(self, initial_message: str, required_tools: list[str] | None = None) -> str:
        """
        Run the ReAct agent loop.
        
        :param initial_message: The user-facing goal message to seed the loop.
        :param required_tools: If specified, the agent cannot finalize until at 
                               least one command containing these keywords is run.
        :return: The final report string.
        """
        history = self.system_prompt + f"\n\nUser Request: {initial_message}\n\nAgent:"
        
        print(f"\n{'='*50}")
        print(f"[ATTENTIONZE] Starting Agent Loop | Model: {self.model}")
        print(f"{'='*50}\n")

        for step in range(1, self.max_loops + 1):
            print(f"\n--- [Loop {step}/{self.max_loops}] Thinking... ---\n")
            
            response = chat_generate(self.model, history)
            history += response + "\n"

            # Check for final report
            report = extract_final_report(response)
            if report is not None:
                # Enforce that required tools have been used before accepting the report
                if required_tools:
                    used = any(
                        tool in cmd
                        for cmd in self.executed_commands
                        for tool in required_tools
                    )
                    if not used and step < 4:
                        print(f"\n[!] Agent tried to finalize too early. Forcing enumeration...")
                        history += (
                            "\nSystem Error: You wrote the final report without running "
                            f"any of the mandatory tools: {required_tools}. "
                            "Execute at least one of these tools first. "
                            "Respond with a <COMMAND> now.\nAgent:"
                        )
                        continue

                self._save_report(report)
                return report

            # Check for command execution
            cmd = extract_command(response)
            if cmd:
                self.executed_commands.append(cmd.lower())
                output = execute_cmd(cmd)
                history += f"\nSystem Output:\n{output}\n\nAgent:"
            else:
                print(f"[WARN] Unexpected format from model.")
                history += (
                    "\nSystem Error: You did not follow the format. "
                    "You MUST use either <COMMAND> your_bash_command </COMMAND> "
                    "or use [FINAL_REPORT] to end. Please try again.\nAgent:"
                )

        print(f"\n[!] Max loops reached ({self.max_loops}). Ending agent.")
        return "Agent reached maximum iterations without a final report."

    def _save_report(self, report: str):
        output_path = "/workspace/output/final_report.md"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        print("\n" + "=" * 50)
        print("FINAL REPORT")
        print("=" * 50)
        print(report)
        print("=" * 50 + "\n")
        
        with open(output_path, "w") as f:
            f.write(report)
        print(f"[+] Report saved to {output_path}")
