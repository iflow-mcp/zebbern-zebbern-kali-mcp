#!/usr/bin/env python3
"""
Check if MCP tools are properly registered.
"""

import sys
sys.path.insert(0, '/app/auto-mcp-upload/data/12666')

# Mock the KaliToolsClient to avoid network connection
class MockKaliClient:
    def __init__(self, server_url, timeout):
        self.server_url = server_url
        self.timeout = timeout

    def check_health(self):
        return {"error": "Mock client - no connection"}

    def safe_get(self, endpoint, params=None):
        return {"error": "Mock client - no connection"}

    def safe_post(self, endpoint, json_data):
        return {"error": "Mock client - no connection"}

    def safe_delete(self, endpoint):
        return {"error": "Mock client - no connection"}

# Patch the import
import mcp_server
original_KaliToolsClient = mcp_server.KaliToolsClient
mcp_server.KaliToolsClient = MockKaliClient

# Now import and setup MCP server
from mcp_server import setup_mcp_server

# Create mock client
mock_client = MockKaliClient("http://localhost:5000", 300)

# Setup MCP server
mcp = setup_mcp_server(mock_client)

# Get the tools
# FastMCP stores tools internally, we need to access them
tools = mcp._tool_manager._tools

print(f"✅ Successfully loaded MCP server")
print(f"✅ Found {len(tools)} registered tools:")
print()

for name, tool in list(tools.items())[:10]:
    print(f"  - {name}")
    if hasattr(tool, 'func') and tool.func.__doc__:
        desc = tool.func.__doc__.strip().split('\n')[0] if tool.func.__doc__ else "No description"
        print(f"    Description: {desc[:80]}...")

if len(tools) > 10:
    print(f"  ... and {len(tools) - 10} more tools")

print(f"\n✅ All {len(tools)} tools are properly registered!")

exit(0)