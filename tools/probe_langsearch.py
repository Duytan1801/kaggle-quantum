#!/usr/bin/env python3
"""probe_langsearch.py — one-off probe of the remote langsearch MCP over HTTP."""
import json
import pathlib
import urllib.request

URL = "https://mcp.langsearch.com/mcp"
KEY = pathlib.Path.home().joinpath('.config/qcc/langsearch_key').read_text().strip()


def rpc(payload):
    hdrs = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream"}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read().decode()


def parse(body):
    for line in body.splitlines():
        if line.startswith("data: "):
            return json.loads(line[6:])
    return json.loads(body)


init = parse(rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
    "protocolVersion": "2024-11-05", "capabilities": {},
    "clientInfo": {"name": "qcc", "version": "1"}}}))
print("init ok:", init.get("result", {}).get("serverInfo"))
rpc({"jsonrpc": "2.0", "method": "notifications/initialized"})
lst = parse(rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
print("tools:", [t["name"] for t in lst["result"]["tools"]])
res = parse(rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
    "name": "web_search",
    "arguments": {"query": "quantum circuit compilation Toffoli minimization", "count": 3}}}))
for c in res.get("result", {}).get("content", []):
    print(c.get("text", "")[:800])
