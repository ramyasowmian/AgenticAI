import subprocess

# API keys 
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from Configuration import GROQ_API_KEY

from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage
from langgraph.graph import MessagesState, StateGraph, START, END
from typing_extensions import TypedDict, NotRequired

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.6,
    reasoning_format="hidden"
)

class State(TypedDict):
    question: str                           # User input
    answer: NotRequired[str]                # Generated answer
    response: NotRequired[AIMessage]        # Complete model response
    input_tokens: NotRequired[int]          # Token information
    output_tokens: NotRequired[int]
    total_tokens: NotRequired[int]

def llm_node(state: State):
    response = llm.invoke(state["question"])
    return {"answer": response.content, "response": response}

def token_counter(state: State):
    response = state["response"]
    usage = response.usage_metadata or {}
    input_tokens = usage.get("input_tokens")
    output_tokens = usage.get("output_tokens")
    total_tokens = usage.get("total_tokens")
    return {"input_tokens": input_tokens, 
            "output_tokens": output_tokens, 
            "total_tokens": total_tokens }

workflow = StateGraph(State)

workflow.add_node("llm", llm_node)
workflow.add_node("token_counter", token_counter)

workflow.add_edge(START, "llm")
workflow.add_edge("llm", "token_counter")
workflow.add_edge("token_counter", END)

app = workflow.compile()
result = app.invoke({"question": "Tell me about Tata Group in detail."})

print("\n Result", result)


# langchain_core re-enables its warnings on import, so filter after importing it
with open("graph4.png", "wb") as f:
    f.write(app.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph4.png"])






