from mcp.server.fastmcp import FastMCP
from aegisdata.tools.spark import execute_pyspark

mcp = FastMCP("AegisData")

@mcp.tool()
def run_pyspark(code: str) -> str:
    """
    Executes PySpark code in a fresh local session.
    The code should include SparkSession initialization and cleanup.
    """
    return execute_pyspark(code)
