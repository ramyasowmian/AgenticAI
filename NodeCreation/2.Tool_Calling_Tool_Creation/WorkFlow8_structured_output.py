import os
import sys
import subprocess
from pathlib import Path

# 1. API Key Configuration
sys.path.append(str(Path(__file__).resolve().parent.parent))
from Configuration import GROQ_API_KEY

from pydantic import BaseModel, Field
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode


# -----------------------------------------------------------------------------
# 2. Tool Definition (Python Function wrapped for the LLM)
# -----------------------------------------------------------------------------
@tool
def calculate_tax(income: float, tax_rate: float) -> float:
    """Calculate the exact total tax given income and tax rate."""
    return income * tax_rate


# -----------------------------------------------------------------------------
# 3. Pydantic Schema for Step 2 (Structured Output Definition)
# -----------------------------------------------------------------------------
class TaxReport(BaseModel):
    """Final structured tax report returned to the user."""
    total_tax: float = Field(description="The exact calculated tax amount")
    status: str = Field(description="Calculation status, e.g. 'calculated'")
    summary: str = Field(description="A concise human-readable summary of the calculation")


# -----------------------------------------------------------------------------
# 4. LangGraph State Definition
# -----------------------------------------------------------------------------
class TaxAgentState(MessagesState):
    final_report: TaxReport | None = None


# -----------------------------------------------------------------------------
# 5. Model Initialization
# -----------------------------------------------------------------------------
base_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=GROQ_API_KEY,
    temperature=0.2
)

# Step 1: Model bound with tools (Action Phase)
# Generates tool_calls for ToolNode to execute
agent_llm = base_llm.bind_tools([calculate_tax])

# Step 2: Model configured with structured output (Formatting Phase)
# Forces the final response into the TaxReport Pydantic class
finalize_llm = base_llm.with_structured_output(TaxReport)


# -----------------------------------------------------------------------------
# 6. Graph Nodes
# -----------------------------------------------------------------------------
def agent_node(state: TaxAgentState):
    """Step 1: Agent decides whether to call a tool or finish."""
    response = agent_llm.invoke(state["messages"])
    return {"messages": [response]}


# ToolNode executes the Python tool function when tool_calls are emitted
tool_node = ToolNode([calculate_tax])


def finalize_node(state: TaxAgentState):
    """Step 2: Takes the conversation history (with the tool result) and formats the final report."""
    report: TaxReport = finalize_llm.invoke(state["messages"])
    return {"final_report": report}


# -----------------------------------------------------------------------------
# 7. Conditional Routing
# -----------------------------------------------------------------------------
def should_continue(state: TaxAgentState) -> str:
    """Check if the last message contains tool_calls.
    If yes -> execute tools.
    If no  -> all tools finished, go to finalize formatting.
    """
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "finalize"


# -----------------------------------------------------------------------------
# 8. Build the Graph
# -----------------------------------------------------------------------------
builder = StateGraph(TaxAgentState)

# Add Nodes
builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)
builder.add_node("finalize", finalize_node)

# Flow Edges
builder.add_edge(START, "agent")

# Conditional Edge from Agent
builder.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",        # If tool_calls exist, run ToolNode
        "finalize": "finalize"   # If all tools finished, run Finalize
    }
)

# Loop back to agent after tool execution so the model can inspect ToolMessage
builder.add_edge("tools", "agent")

# Finalize ends the workflow
builder.add_edge("finalize", END)

# Compile
app = builder.compile()


# -----------------------------------------------------------------------------
# 9. Save and Display Graph PNG
# -----------------------------------------------------------------------------
try:
    with open("graph8.png", "wb") as f:
        f.write(app.get_graph().draw_mermaid_png())
    subprocess.run(["open", "graph8.png"])
except Exception as e:
    print(f"Could not render graph image: {e}")


# -----------------------------------------------------------------------------
# 10. Run the Workflow
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    initial_prompt = "Income $100k, tax rate 15%"
    print(f"\n--- User Query: '{initial_prompt}' ---\n")

    result = app.invoke({
        "messages": [HumanMessage(content=initial_prompt)]
    })

    print("\n--- Complete Conversation History ---")
    for msg in result["messages"]:
        print(f"[{msg.__class__.__name__}]: {msg.content}")
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            print(f"   ↳ tool_calls: {msg.tool_calls}")

    print("\n--- Final Structured Output (Step 2 Pydantic Object) ---")
    final_obj: TaxReport = result["final_report"]
    print("Type       :", type(final_obj))
    print("total_tax  :", final_obj.total_tax)
    print("status     :", final_obj.status)
    print("summary    :", final_obj.summary)
    print("\nAs Dictionary:", final_obj.model_dump())

