from __future__ import annotations

import os
import sys

# Ensure the project root is on sys.path so absolute imports work whether
# this file is executed directly (fastmcp run) or imported as a package.
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from fastmcp import FastMCP

from mcp_server.tools.filesystem import read_write_file
from mcp_server.tools.simulation import run_simulation
from mcp_server.tools.state_query import get_state

mcp = FastMCP("python-fastmcp-server")

mcp.tool()(run_simulation)
mcp.tool()(get_state)
mcp.tool()(read_write_file)
