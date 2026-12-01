import subprocess
import sys
from pathlib import Path

# -----------------------------------------------------------------------------
# 1. API Key Configuration
# -----------------------------------------------------------------------------
sys.path.append(str(Path(__file__).resolve().parent.parent))
from Configuration import GROQ_API_KEY

from langchain_groq import ChatGroq
from langchain_core.messages import AIMessage
from langgraph.graph import MessagesState, StateGraph, START, END
from typing_extensions import TypedDict, NotRequired


# -----------------------------------------------------------------------------
# 2. Model Initialization
# -----------------------------------------------------------------------------
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.6,
    reasoning_format="hidden"
)


# -----------------------------------------------------------------------------
# 3. LangGraph State Definition
# -----------------------------------------------------------------------------
class State(TypedDict):
    """State tracking the user question, LLM reply, and token usage counts."""
    question: str                           # User input
    answer: NotRequired[str]                # Generated answer
    response: NotRequired[AIMessage]        # Complete model response
    input_tokens: NotRequired[int]          # Token information
    output_tokens: NotRequired[int]
    total_tokens: NotRequired[int]


# -----------------------------------------------------------------------------
# 4. Graph Nodes
# -----------------------------------------------------------------------------
def llm_node(state: State):
    """Call the LLM with the user question and store both text and full AIMessage."""
    response = llm.invoke(state["question"])
    return {"answer": response.content, "response": response}


def token_counter(state: State):
    """Extract input, output, and total token counts from the AIMessage usage metadata."""
    response = state["response"]
    usage = response.usage_metadata or {}
    input_tokens = usage.get("input_tokens")
    output_tokens = usage.get("output_tokens")
    total_tokens = usage.get("total_tokens")
    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
    }


# -----------------------------------------------------------------------------
# 5. Build the Graph
# -----------------------------------------------------------------------------
workflow = StateGraph(State)

# Add Nodes
workflow.add_node("llm", llm_node)
workflow.add_node("token_counter", token_counter)

# Flow Edges
workflow.add_edge(START, "llm")
workflow.add_edge("llm", "token_counter")
workflow.add_edge("token_counter", END)

# Compile
app = workflow.compile()


# -----------------------------------------------------------------------------
# 6. Run the Workflow
# -----------------------------------------------------------------------------
result = app.invoke({"question": "Tell me about Tata Group in detail."})
print("\n Result", result)


# -----------------------------------------------------------------------------
# 7. Save and Display Graph PNG
# -----------------------------------------------------------------------------
# langchain_core re-enables its warnings on import, so filter after importing it
with open("graph4.png", "wb") as f:
    f.write(app.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph4.png"])






