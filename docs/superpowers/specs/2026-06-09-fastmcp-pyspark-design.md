# Design Spec: FastMCP PySpark Executor

## Overview
Initialize a FastMCP server for the AegisData project to allow a LangGraph agent to execute generated PySpark code in a local environment.

## Architecture
Modular structure to ensure scalability and separation of concerns.

### Files
- `main.py`: Entry point for the application.
- `src/aegisdata/server.py`: Defines the FastMCP instance and registers tools.
- `src/aegisdata/tools/spark.py`: Contains the `execute_pyspark` tool implementation.

### Components
1. **FastMCP Server**: Initialized in `server.py` as `mcp = FastMCP("AegisData")`.
2. **PySpark Tool**: 
   - **Name**: `execute_pyspark`
   - **Function**: Receives PySpark code as a string, executes it, and returns the result/logs.
   - **Session Management**: Each call will create a fresh `SparkSession` and stop it after execution to ensure isolation.

## Data Flow
1. LangGraph agent calls `execute_pyspark`.
2. The MCP server captures the `code` string.
3. The tool:
   - Writes the `code` to a temporary Python file.
   - Executes the file using `subprocess.run([sys.executable, temp_file])`.
   - Captures `stdout` and `stderr` from the subprocess.
4. Returns the captured logs and any results.

## Dependencies
- `fastmcp`: For the MCP server implementation.
- `pyspark`: For PySpark execution.

## Success Criteria
- The MCP server starts successfully.
- The `execute_pyspark` tool is discoverable.
- Executing a simple PySpark job (e.g., `spark.range(5).show()`) via the tool returns the expected output.
