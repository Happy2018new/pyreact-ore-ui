"""Stdio MCP client for the locally installed mcdk-assistant."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_CANDIDATES = (
    Path.home() / ".gemini" / "tools" / "mcdk-assistant" / "v0.2.8" / "mcdk-assistant.exe",
    Path.home() / ".gemini" / "tools" / "mcdk-assistant" / "v0.2.8" / "mcdk-asst-lite.exe",
)


def resolve_binary(explicit=None):
    if explicit:
        path = Path(explicit).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError("mcdk-assistant binary not found: " + str(path))
        return path
    env_exe = os.environ.get("MCDK_ASSISTANT_EXE")
    if env_exe:
        path = Path(env_exe).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError("MCDK_ASSISTANT_EXE not found: " + str(path))
        return path
    for candidate in DEFAULT_CANDIDATES:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError(
        "mcdk-assistant binary not found. Pass --exe, set MCDK_ASSISTANT_EXE, "
        "or install under ~/.gemini/tools/mcdk-assistant/v0.2.8/."
    )


def call(binary, tool, command):
    process = subprocess.Popen(
        [str(binary), "--stdio"],
        cwd=str(binary.parent),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )

    def send(message):
        process.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
        process.stdin.flush()

    def receive(identity):
        for line in iter(process.stdout.readline, b""):
            try:
                result = json.loads(line)
            except ValueError:
                continue
            if result.get("id") == identity:
                return result
        raise RuntimeError("mcdk-assistant exited before replying")

    try:
        send({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "pyreact-ore-ui", "version": "2.0.0"},
            },
        })
        receive(1)
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        if tool == "list_tools":
            send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        else:
            send({
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": tool, "arguments": {"command": command}},
            })
        return receive(2)
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Call local mcdk-assistant over MCP stdio.")
    parser.add_argument(
        "tool",
        help="MCP tool name (e.g. minecraft_docs, minecraft_py, minecraft_ui, minecraft_sapi) or list_tools",
    )
    parser.add_argument("--command", default="", help="Command string passed to the MCP tool")
    parser.add_argument("--exe", default=None, help="Explicit path to mcdk-assistant(.exe)")
    args = parser.parse_args()
    if args.tool != "list_tools" and not args.command:
        parser.error("--command is required unless tool is list_tools")
    binary = resolve_binary(args.exe)
    result = call(binary, args.tool, args.command)
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    sys.exit(1 if result.get("error") or result.get("result", {}).get("isError") else 0)
