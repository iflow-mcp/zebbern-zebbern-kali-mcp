#!/usr/bin/env python3
"""
Wrapper script for mcp_server.py that reduces health check timeout.
This allows the MCP server to start quickly even when Kali server is unavailable.
"""

import sys
import os

# Change to the script directory
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Monkey-patch the KaliToolsClient to reduce health check timeout
import mcp_server

# Save the original __init__ method
original_init = mcp_server.KaliToolsClient.__init__

# Create a patched __init__ method that reduces timeout for health check
class PatchedKaliToolsClient(mcp_server.KaliToolsClient):
    def __init__(self, server_url, timeout=300):
        # Call original init
        original_init(self, server_url, timeout)
    
    def check_health(self):
        # Override check_health to use shorter timeout
        original_timeout = self.timeout
        self.timeout = 5  # Short timeout for health check (5 seconds)
        result = super().check_health()
        self.timeout = original_timeout  # Restore original timeout
        return result

# Replace the class
mcp_server.KaliToolsClient = PatchedKaliToolsClient

# Import and run the main function
if __name__ == "__main__":
    mcp_server.main()