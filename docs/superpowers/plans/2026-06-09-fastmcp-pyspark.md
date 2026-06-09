# FastMCP PySpark Executor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a modular FastMCP server with a tool to execute PySpark code using `subprocess.run([sys.executable, temp_file])`.

**Architecture:** Modular structure with `main.py` as entry point, `src/aegisdata/server.py` for MCP logic, and `src/aegisdata/tools/spark.py` for tool logic.

**Tech Stack:** FastMCP, PySpark, uv (package manager).

---

### Task 1: Environment Setup

**Files:**
- Modify: `pyproject.toml`

- [ ] **Step 1: Add dependencies to pyproject.toml**

Run: `uv add fastmcp pyspark`
Expected: `pyproject.toml` updated with dependencies.

- [ ] **Step 2: Verify installation**

Run: `uv pip list | grep -E "fastmcp|pyspark"`
Expected: Both packages listed.

- [ ] **Step 3: Commit**

```bash
git add pyproject.toml
git commit -m "chore: add fastmcp and pyspark dependencies"
```

---

### Task 2: Implement Spark Tool Logic

**Files:**
- Create: `src/aegisdata/tools/spark.py`
- Test: `tests/test_spark_tool.py`

- [ ] **Step 1: Write a test for PySpark execution**

```python
import pytest
from aegisdata.tools.spark import execute_pyspark

def test_execute_pyspark_success():
    code = "from pyspark.sql import SparkSession\nspark = SparkSession.builder.appName('test').getOrCreate()\nprint(spark.range(1).count())\nspark.stop()"
    result = execute_pyspark(code)
    assert "1" in result
    assert "error" not in result.lower()

def test_execute_pyspark_error():
    code = "invalid code"
    result = execute_pyspark(code)
    assert "SyntaxError" in result
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_spark_tool.py -v`
Expected: FAIL (Module not found)

- [ ] **Step 3: Implement execute_pyspark**

```python
import subprocess
import sys
import tempfile
import os

def execute_pyspark(code: str) -> str:
    """Executes PySpark code in a separate process and returns output."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_file = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, temp_file],
            capture_output=True,
            text=True,
            check=False
        )
        return result.stdout + result.stderr
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_spark_tool.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/aegisdata/tools/spark.py tests/test_spark_tool.py
git commit -m "feat: implement execute_pyspark tool logic"
```

---

### Task 3: Initialize FastMCP Server

**Files:**
- Create: `src/aegisdata/server.py`
- Create: `src/aegisdata/__init__.py`
- Create: `src/aegisdata/tools/__init__.py`

- [ ] **Step 1: Create package structure**

Run: `mkdir -p src/aegisdata/tools && touch src/aegisdata/__init__.py src/aegisdata/tools/__init__.py`

- [ ] **Step 2: Implement server.py**

```python
from fastmcp import FastMCP
from aegisdata.tools.spark import execute_pyspark

mcp = FastMCP("AegisData")

@mcp.tool()
def run_pyspark(code: str) -> str:
    """
    Executes PySpark code in a fresh local session.
    The code should include SparkSession initialization and cleanup.
    """
    return execute_pyspark(code)
```

- [ ] **Step 3: Commit**

```bash
git add src/aegisdata/server.py src/aegisdata/__init__.py src/aegisdata/tools/__init__.py
git commit -m "feat: initialize FastMCP server and register run_pyspark tool"
```

---

### Task 4: Configure Entry Point

**Files:**
- Modify: `main.py`

- [ ] **Step 1: Update main.py to start the MCP server**

```python
from aegisdata.server import mcp

def main():
    mcp.run()

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Verify server can start (dry run)**

Run: `python main.py --help` (FastMCP usually provides CLI help)
Expected: MCP server help output.

- [ ] **Step 3: Commit**

```bash
git add main.py
git commit -m "feat: set main.py as MCP server entry point"
```

---

### Task 5: Final Verification

- [ ] **Step 1: Run integration test**

Create `tests/test_integration.py`:
```python
from aegisdata.server import mcp

def test_tool_registered():
    tools = mcp.list_tools()
    tool_names = [t.name for t in tools]
    assert "run_pyspark" in tool_names
```

Run: `pytest tests/test_integration.py -v`
Expected: PASS

- [ ] **Step 2: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration test for tool registration"
```
