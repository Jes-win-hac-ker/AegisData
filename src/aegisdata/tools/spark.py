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
