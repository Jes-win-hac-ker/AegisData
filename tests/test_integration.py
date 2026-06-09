from aegisdata.server import mcp

import pytest

@pytest.mark.anyio
async def test_tool_registered():
    tools = await mcp.list_tools()
    tool_names = [t.name for t in tools]
    assert "run_pyspark" in tool_names


