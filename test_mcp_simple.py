#!/usr/bin/env python3
"""
Simple test to verify MCP server can list tools without executing them.
"""

import subprocess
import json
import time

def test_mcp_tools_list():
    """Test if MCP server can list tools."""
    print("Starting MCP server...")
    
    # Start the MCP server
    proc = subprocess.Popen(
        ["/app/auto-mcp-upload/.venv/bin/python", "mcp_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.PIPE,
        text=True
    )
    
    # Wait a bit for server to initialize
    time.sleep(2)
    
    # Try to communicate with MCP server
    # Send a tools/list request
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list"
    }
    
    try:
        # Write request to stdin
        proc.stdin.write(json.dumps(request) + "\n")
        proc.stdin.flush()
        
        # Wait for response with timeout
        try:
            stdout, stderr = proc.communicate(timeout=5)
            
            # Parse response
            if stdout:
                print("Server output:")
                print(stdout)
                
                # Try to parse as JSON
                try:
                    response = json.loads(stdout.strip().split('\n')[-1])
                    if "result" in response and "tools" in response["result"]:
                        tools = response["result"]["tools"]
                        print(f"\n✅ Success! Found {len(tools)} tools")
                        for tool in tools[:5]:  # Show first 5 tools
                            print(f"  - {tool.get('name', 'unknown')}")
                        if len(tools) > 5:
                            print(f"  ... and {len(tools) - 5} more tools")
                        return True
                except json.JSONDecodeError as e:
                    print(f"Could not parse JSON: {e}")
                    
            if stderr:
                print("Server errors:")
                print(stderr)
                
        except subprocess.TimeoutExpired:
            print("Server did not respond within timeout")
            proc.kill()
            
    except Exception as e:
        print(f"Error during test: {e}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
    
    return False

if __name__ == "__main__":
    success = test_mcp_tools_list()
    exit(0 if success else 1)