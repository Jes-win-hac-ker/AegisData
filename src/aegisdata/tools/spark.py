import subprocess
import sys
import tempfile
import os

def execute_pyspark(code: str) -> str:
    """Executes PySpark code in a separate process and returns output."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(code)
        temp_file = f.name
    
    # Path to compatibility shims for Java 26
    # These are required to bypass removals of internal APIs (Cleaner, Subject)
    lib_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "lib"))
    base_patch = os.path.join(lib_dir, "java-base-patch.jar")
    spark_shim = os.path.join(lib_dir, "spark-shim.jar")

    # Comprehensive JDK options for Java 17 through 26 compatibility
    jdk_options = (
        "--add-opens=java.base/java.lang=ALL-UNNAMED "
        "--add-opens=java.base/java.lang.invoke=ALL-UNNAMED "
        "--add-opens=java.base/java.lang.reflect=ALL-UNNAMED "
        "--add-opens=java.base/java.io=ALL-UNNAMED "
        "--add-opens=java.base/java.net=ALL-UNNAMED "
        "--add-opens=java.base/java.nio=ALL-UNNAMED "
        "--add-opens=java.base/java.util=ALL-UNNAMED "
        "--add-opens=java.base/java.util.concurrent=ALL-UNNAMED "
        "--add-opens=java.base/java.util.concurrent.atomic=ALL-UNNAMED "
        "--add-opens=java.base/sun.nio.ch=ALL-UNNAMED "
        "--add-opens=java.base/sun.nio.cs=ALL-UNNAMED "
        "--add-opens=java.base/sun.security.action=ALL-UNNAMED "
        "--add-opens=java.base/sun.util.calendar=ALL-UNNAMED "
        "--add-opens=java.security.jgss/sun.security.krb5=ALL-UNNAMED "
        f"--patch-module java.base={base_patch} "
        "--add-exports java.base/jdk.internal.ref=ALL-UNNAMED"
    )
    
    env = os.environ.copy()
    env["JDK_JAVA_OPTIONS"] = jdk_options.strip()
    # Force Spark to use our shadowed UserGroupInformation
    env["PYSPARK_SUBMIT_ARGS"] = f'--driver-class-path "{spark_shim}" --jars "{spark_shim}" pyspark-shell'
    # Suppress most Spark logging to focus on script output
    env["SPARK_LOG_LEVEL"] = "WARN"

    try:
        result = subprocess.run(
            [sys.executable, temp_file],
            capture_output=True,
            text=True,
            check=False,
            env=env
        )
        return result.stdout + result.stderr
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
