import asyncio
import os
import sys
import urllib.request
import urllib.error
import json
from agent_core.graph import graph
from langchain_core.messages import HumanMessage

# Just clear the screen initially for a fresh run
os.system('clear' if os.name == 'posix' else 'cls')

def unload_ollama_model(model_name: str):
    """
    Sends a request to Ollama to unload the specified model from memory.
    """
    ollama_host = os.environ.get("OLLAMA_HOST", "http://localhost:11434").strip()
    # Normalize OLLAMA_HOST to include http:// protocol if missing
    if not ollama_host.startswith("http://") and not ollama_host.startswith("https://"):
        ollama_host = f"http://{ollama_host}"
    
    url = f"{ollama_host}/api/generate"
    data = json.dumps({
        "model": model_name,
        "keep_alive": 0
    }).encode("utf-8")
    
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    print(f"\n🔄 Unloading model '{model_name}' from Ollama memory...")
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            if response.status == 200:
                print(f"✅ Successfully unloaded model '{model_name}'.")
            else:
                print(f"⚠️ Failed to unload model (status: {response.status}).")
    except urllib.error.URLError as e:
        print(f"⚠️ Ollama is unreachable or error occurred while unloading model: {e}")
    except Exception as e:
        print(f"⚠️ Unexpected error while unloading model: {e}")

async def main():
    """
    Runner script to interact with the PySpark LangGraph Agent (using Ollama).
    """
    print("🚀 AegisData PySpark Agent Runner (Local Ollama)")
    print("---------------------------------------------")
    
    # Get user input
    query = input("Enter your PySpark task: ")
    
    if not query.strip():
        print("Empty query. Exiting.")
        return

    # Initial state
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "iterations": 0
    }
    
    try:
        # We only use astream to drive the graph. 
        # All the rich printing is now handled internally by the nodes in graph.py
        async for event in graph.astream(initial_state, stream_mode="values"):
            pass
            
    except Exception as e:
        print(f"\n❌ Error during execution: {str(e)}")
    finally:
        # Unload the model to free VRAM/RAM
        unload_ollama_model("qwen2.5-coder:7b")

if __name__ == "__main__":
    # Ensure src is in path
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
    asyncio.run(main())
