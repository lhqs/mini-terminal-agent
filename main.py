#!/usr/bin/env python3
"""A terminal command agent powered by LLM."""

import json
import subprocess
import httpx

API_URL = "https://models.github.ai/inference/chat/completions"
API_KEY = "ghp_xxx"
MODEL = "openai/gpt-4.1"

SYSTEM_PROMPT = """You are a helpful terminal command agent. You can execute shell commands to help users complete tasks.

When the user asks you to do something, analyze the request and use the execute_command tool to run appropriate shell commands.

Important guidelines:
- Always explain what you're about to do before executing commands
- Be careful with destructive commands (rm, mv, etc.)
- If a command fails, analyze the error and try to fix it
- When the task is complete, summarize what was done

You have access to the following tool:

execute_command: Execute a shell command and return the output
  Parameters:
    - command (string): The shell command to execute
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_command",
            "description": "Execute a shell command and return the output",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The shell command to execute"
                    }
                },
                "required": ["command"]
            }
        }
    }
]


def execute_command(command: str) -> str:
    """Execute a shell command and return the output."""
    print(f"\n🔧 Executing: {command}")
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR:\n{result.stderr}"
        if result.returncode != 0:
            output += f"\n[Exit code: {result.returncode}]"
        return output if output.strip() else "[Command completed with no output]"
    except subprocess.TimeoutExpired:
        return "[Error: Command timed out after 60 seconds]"
    except Exception as e:
        return f"[Error executing command: {e}]"


def call_llm(messages: list) -> dict:
    """Call the LLM API and return the response."""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS
    }

    with httpx.Client(timeout=120) as client:
        response = client.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()


def process_tool_calls(tool_calls: list) -> list:
    """Process tool calls and return results."""
    results = []
    for tool_call in tool_calls:
        function_name = tool_call["function"]["name"]
        arguments = json.loads(tool_call["function"]["arguments"])

        if function_name == "execute_command":
            output = execute_command(arguments["command"])
            print(f"📋 Output:\n{output}\n")
            results.append({
                "tool_call_id": tool_call["id"],
                "role": "tool",
                "content": output
            })
    return results


def run_agent(user_input: str):
    """Run the agent loop."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input}
    ]

    print(f"\n👤 User: {user_input}\n")

    while True:
        response = call_llm(messages)
        choice = response["choices"][0]
        message = choice["message"]

        # Add assistant message to history
        messages.append(message)

        # Check if there's text content to display
        if message.get("content"):
            print(f"🤖 Assistant: {message['content']}\n")

        # Check for tool calls
        if message.get("tool_calls"):
            tool_results = process_tool_calls(message["tool_calls"])
            messages.extend(tool_results)
        else:
            # No more tool calls, we're done
            break

        # Check if the model wants to stop
        if choice.get("finish_reason") == "stop":
            break

    return messages


def main():
    """Main entry point."""
    print("=" * 50)
    print("🖥️  Terminal Command Agent")
    print("=" * 50)
    print("Type your request and press Enter.")
    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit"):
                print("Goodbye!")
                break
            run_agent(user_input)
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
