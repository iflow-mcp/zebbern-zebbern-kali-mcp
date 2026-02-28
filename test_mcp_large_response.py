#!/usr/bin/env python3
"""
Custom MCP test script that handles large responses.
"""

import asyncio
import json
import sys
import os

async def test_mcp_server():
    """Test MCP server with large response handling."""
    print("Starting MCP server test...")
    
    # Start the MCP server
    proc = await asyncio.create_subprocess_exec(
        "/app/auto-mcp-upload/.venv/bin/python",
        "mcp_server_wrapper.py",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd="/app/auto-mcp-upload/data/12666"
    )
    
    # Wait for server to start
    await asyncio.sleep(2)
    
    try:
        # Send initialize request
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        proc.stdin.write(json.dumps(init_request).encode() + b'\n')
        await proc.stdin.drain()
        
        # Read initialize response
        init_response = await read_large_json(proc.stdout)
        if init_response and "error" not in init_response:
            print("✅ Initialize successful")
        else:
            print(f"❌ Initialize failed: {init_response}")
            return False
        
        # Send tools/list request
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {}
        }
        
        proc.stdin.write(json.dumps(tools_request).encode() + b'\n')
        await proc.stdin.drain()
        
        # Read tools response (this will be large)
        tools_response = await read_large_json(proc.stdout)
        
        if tools_response and "result" in tools_response and "tools" in tools_response["result"]:
            tools = tools_response["result"]["tools"]
            print(f"✅ Successfully retrieved {len(tools)} tools!")
            print("\nFirst 5 tools:")
            for i, tool in enumerate(tools[:5], 1):
                print(f"  {i}. {tool.get('name', 'unknown')}")
                desc = tool.get('description', 'No description')[:60]
                print(f"     {desc}...")
            
            if len(tools) > 5:
                print(f"\n  ... and {len(tools) - 5} more tools")
            
            return True
        else:
            print(f"❌ Failed to get tools: {tools_response}")
            return False
            
    except Exception as e:
        print(f"❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        proc.terminate()
        try:
            await asyncio.wait_for(proc.wait(), timeout=2)
        except asyncio.TimeoutError:
            proc.kill()

async def read_large_json(reader):
    """Read JSON response that may span multiple lines or be very large."""
    buffer = b''
    while True:
        try:
            # Read with a larger limit
            chunk = await asyncio.wait_for(reader.read(65536), timeout=10)
            if not chunk:
                break
            buffer += chunk
            
            # Try to parse JSON from buffer
            try:
                # Try to find complete JSON objects
                text = buffer.decode('utf-8')
                lines = text.split('\n')
                
                for i, line in enumerate(lines):
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith('{'):
                        try:
                            return json.loads(line)
                        except json.JSONDecodeError:
                            # Not complete JSON yet, continue accumulating
                            continue
                            
                # If we've processed all lines and haven't found complete JSON,
                # continue reading
                if buffer.endswith(b'\n'):
                    # We have a complete line but it wasn't valid JSON
                    # Skip it and continue
                    buffer = b''
                    
            except UnicodeDecodeError:
                # Incomplete UTF-8 sequence, continue reading
                continue
                
        except asyncio.TimeoutError:
            print("Timeout while reading response")
            return None
    
    return None

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server())
    sys.exit(0 if success else 1)