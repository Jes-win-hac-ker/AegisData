from fastapi.testclient import TestClient
from app import app
from unittest.mock import patch
from langchain_core.messages import HumanMessage, AIMessage

client = TestClient(app)

def test_run_agent_validation():
    response = client.post("/run_agent", json={"prompt": ""})
    assert response.status_code == 400
    assert "Prompt cannot be empty" in response.json()["detail"]

    # Test extra field is forbidden
    response = client.post("/run_agent", json={"prompt": "hello", "extra": "not allowed"})
    assert response.status_code == 422

@patch("app.graph.ainvoke")
@patch("app.unload_ollama_model")
def test_run_agent_success(mock_unload, mock_ainvoke):
    # Mock final state returned by LangGraph graph
    mock_ainvoke.return_value = {
        "pyspark_code": "print('hello')",
        "execution_logs": "hello\n",
        "iterations": 2
    }
    
    response = client.post("/run_agent", json={"prompt": "test prompt"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["pyspark_code"] == "print('hello')"
    assert data["execution_output"] == "hello\n"
    assert data["retry_count"] == 1
    
    # Ensure unload_ollama_model was called
    mock_unload.assert_called_once_with("qwen2.5-coder:7b")
