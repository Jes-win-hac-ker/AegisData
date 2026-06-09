import pytest
from aegisdata.tools.spark import execute_pyspark

def test_execute_pyspark_success():
    code = """from pyspark.sql import SparkSession
spark = SparkSession.builder.appName('test') \\
    .config("spark.driver.extraJavaOptions", "--add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.lang.invoke=ALL-UNNAMED --add-opens=java.base/java.lang.reflect=ALL-UNNAMED --add-opens=java.base/java.io=ALL-UNNAMED --add-opens=java.base/java.net=ALL-UNNAMED --add-opens=java.base/java.nio=ALL-UNNAMED --add-opens=java.base/java.util=ALL-UNNAMED --add-opens=java.base/java.util.concurrent=ALL-UNNAMED --add-opens=java.base/java.util.concurrent.atomic=ALL-UNNAMED --add-opens=java.base/sun.nio.ch=ALL-UNNAMED --add-opens=java.base/sun.nio.cs=ALL-UNNAMED --add-opens=java.base/sun.security.action=ALL-UNNAMED --add-opens=java.base/sun.util.calendar=ALL-UNNAMED --add-opens=java.security.jgss/sun.security.krb5=ALL-UNNAMED") \\
    .getOrCreate()
print(spark.range(1).count())
spark.stop()"""
    result = execute_pyspark(code)
    assert "1" in result


def test_execute_pyspark_error():
    code = "invalid code"
    result = execute_pyspark(code)
    assert "SyntaxError" in result
