from typing import Annotated, TypedDict, List, Union, Literal
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph.message import add_messages
from langchain_ollama import ChatOllama
import os
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import re

# ANSI Colors for terminal output
C_BLUE = '\033[94m'
C_GREEN = '\033[92m'
C_YELLOW = '\033[93m'
C_MAGENTA = '\033[95m'
C_RESET = '\033[0m'

# 1. Define the Pipeline State
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    pyspark_code: str
    execution_logs: str
    iterations: int

# 2. Define the Code Generation Logic (using Ollama)
async def generate_code(state: AgentState):
    """
    Analyzes the user request (or previous errors) and generates/fixes PySpark code.
    """
    messages = state["messages"]
    
    print(f"\n{C_BLUE}=================================================={C_RESET}")
    print(f"{C_BLUE}🧠 [AI NODE: GENERATION & REASONING]{C_RESET}")
    print(f"{C_BLUE}=================================================={C_RESET}")
    
    # Print what the AI is receiving
    print(f"{C_MAGENTA}📥 WHAT THE AI IS RECEIVING (LAST 2 MESSAGES):{C_RESET}")
    for msg in messages[-2:]:
        prefix = "USER/SYSTEM" if isinstance(msg, HumanMessage) else "PREVIOUS AI OUTPUT"
        print(f"[{prefix}]:\n{msg.content}\n{'-'*30}")
    
    # Initialize Ollama
    llm = ChatOllama(model="qwen2.5-coder:7b", temperature=0)
    
    system_prompt = SystemMessage(content="""You are a PySpark expert. 
Your task is to write or fix PySpark code based on the user's request and any execution logs provided.
CRITICAL: 
1. Always include SparkSession initialization with Java 17+ flags:
   .config("spark.driver.extraJavaOptions", "--add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.nio=ALL-UNNAMED --add-opens=java.base/sun.nio.ch=ALL-UNNAMED")
2. Always end the script with spark.stop().
3. Only output raw Python code. Do not include markdown blocks like ```python. 
4. If execution logs show an error, analyze it and provide the corrected code.""")
    
    print(f"\n{C_MAGENTA}⏳ WAITING FOR OLLAMA TO THINK...{C_RESET}")
    response = await llm.ainvoke([system_prompt] + messages)
    content = response.content
    
    print(f"\n{C_MAGENTA}📤 RAW OUTPUT FROM OLLAMA (HOW IT THINKS):{C_RESET}")
    print(content)
    
    # Post-processing: Security filter to extract only Python code
    code_pattern = r"```(?:python|py)?\s*\n(.*?)\n```"
    match = re.search(code_pattern, content, re.DOTALL)
    
    if match:
        generated_code = match.group(1).strip()
    else:
        # Fallback: Strip chatty text by finding the first import statement
        lines = content.split('\n')
        code_lines = []
        in_code_block = False
        
        for line in lines:
            stripped_line = line.strip()
            if not in_code_block:
                # Detect start of Python code (standard imports)
                if stripped_line.startswith("import ") or stripped_line.startswith("from "):
                    in_code_block = True
                    code_lines.append(line)
            else:
                code_lines.append(line)
                
        if in_code_block:
            generated_code = "\n".join(code_lines).strip()
        else:
            # Last resort if no backticks and no imports
            generated_code = content.strip()

    print(f"\n{C_MAGENTA}✂️ PARSED CODE (SENT TO EXECUTION):{C_RESET}")
    print(generated_code)
    print(f"{C_BLUE}=================================================={C_RESET}\n")

    return {
        "pyspark_code": generated_code,
        "messages": [AIMessage(content=f"Generated PySpark code:\n{generated_code}")],
        "iterations": state.get("iterations", 0) + 1
    }

# 3. Define the Execution Logic
async def execute_node(state: AgentState):
    """
    Acts as an MCP client: sends code to the server and captures results.
    """
    code = state["pyspark_code"]
    
    print(f"\n{C_GREEN}=================================================={C_RESET}")
    print(f"{C_GREEN}⚙️ [EXECUTION NODE: FAST MCP]{C_RESET}")
    print(f"{C_GREEN}=================================================={C_RESET}")
    print(f"{C_GREEN}🚀 Executing code in isolated PySpark sandbox...{C_RESET}")
    
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "main.py"],
        env=os.environ.copy()
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool("run_pyspark", arguments={"code": code})
                
                logs = ""
                for content in result.content:
                    if content.type == "text":
                        logs += content.text
                
                print(f"\n{C_GREEN}📥 RAW EXECUTION LOGS FROM MCP:{C_RESET}")
                print(logs)
                print(f"{C_GREEN}=================================================={C_RESET}\n")
                
                return {
                    "execution_logs": logs,
                    "messages": [HumanMessage(content=f"Execution Logs:\n{logs}")]
                }
    except Exception as e:
        error_msg = f"MCP Client Error: {str(e)}"
        print(f"\n{C_GREEN}❌ EXECUTION FAILED WITH ERROR:{C_RESET}")
        print(error_msg)
        print(f"{C_GREEN}=================================================={C_RESET}\n")
        return {
            "execution_logs": error_msg,
            "messages": [HumanMessage(content=error_msg)]
        }

# 4. Define the Routing Logic (Escalation)
def router(state: AgentState) -> Literal["generate_code", "end"]:
    """
    Decides whether to continue fixing the code or to finish.
    """
    logs = state.get("execution_logs", "").lower()
    iterations = state.get("iterations", 0)
    
    error_markers = ["error", "exception", "traceback", "syntaxerror", "failed"]
    has_error = any(marker in logs for marker in error_markers)
    
    print(f"\n{C_YELLOW}=================================================={C_RESET}")
    print(f"{C_YELLOW}🚦 [ROUTER NODE]{C_RESET}")
    
    if has_error and iterations < 3:
        print(f"{C_YELLOW}⚠️ Error detected in logs (Iteration {iterations}). Routing back to AI for self-correction.{C_RESET}")
        print(f"{C_YELLOW}=================================================={C_RESET}\n")
        return "generate_code"
    
    if has_error:
        print(f"{C_YELLOW}🛑 Max iterations (3) reached. Forcing stop.{C_RESET}")
    else:
        print(f"{C_YELLOW}✅ Execution successful. Ending flow.{C_RESET}")
        
    print(f"{C_YELLOW}=================================================={C_RESET}\n")
    return "end"

# 5. Define the Graph
builder = StateGraph(AgentState)

# Add nodes
builder.add_node("generate_code", generate_code)
builder.add_node("execute_code", execute_node)

# Define flow
builder.add_edge(START, "generate_code")
builder.add_edge("generate_code", "execute_code")

# Add conditional routing after execution
builder.add_conditional_edges(
    "execute_code",
    router,
    {
        "generate_code": "generate_code",
        "end": END
    }
)

# Compile the graph
graph = builder.compile()
