import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from typing import List
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# Ensure src is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from agent_core.graph import graph
from run_agent import unload_ollama_model

app = FastAPI(
    title="AegisData PySpark Agent Microservice",
    description="FastAPI microservice executing a LangGraph-based PySpark agent with self-healing capabilities.",
    version="1.0.0"
)

class AgentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str

class AgentResponse(BaseModel):
    status: str
    pyspark_code: str
    execution_output: str
    retry_count: int

@app.post("/run_agent", response_model=AgentResponse)
async def run_agent(payload: AgentRequest):
    prompt = payload.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")
    
    initial_state = {
        "messages": [HumanMessage(content=prompt)],
        "iterations": 0
    }
    
    try:
        # Invoke the graph asynchronously
        final_state = await graph.ainvoke(initial_state)
        
        logs = final_state.get("execution_logs", "")
        error_markers = ["error", "exception", "traceback", "syntaxerror", "failed"]
        has_error = any(marker in logs.lower() for marker in error_markers)
        status = "error" if has_error else "success"
        
        # Calculations: iterations tracks attempts (the first run sets it to 1, hence retries = iterations - 1)
        iterations = final_state.get("iterations", 1)
        retry_count = max(0, iterations - 1)
        
        return AgentResponse(
            status=status,
            pyspark_code=final_state.get("pyspark_code", ""),
            execution_output=logs,
            retry_count=retry_count
        )
    except Exception as e:
        return AgentResponse(
            status="error",
            pyspark_code="",
            execution_output=f"Execution error: {str(e)}",
            retry_count=0
        )
    finally:
        # Unload the model to free VRAM/RAM
        try:
            unload_ollama_model("qwen2.5-coder:7b")
        except Exception as ex:
            print(f"Failed to unload model: {ex}", file=sys.stderr)
