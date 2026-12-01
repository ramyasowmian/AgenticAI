
import subprocess  # For opening the rendered Mermaid PNG
import warnings
from langchain_core._api.deprecation import LangChainPendingDeprecationWarning

# Scripts can't render inline images, so suppress deprecation noise and save PNG
warnings.filterwarnings("ignore", category=LangChainPendingDeprecationWarning)

from langgraph.graph import StateGraph, START, END
from StateCreation import State, helloNode, firstNode, secondNode


# -----------------------------------------------------------------------------
# 1. Build the Graph
# -----------------------------------------------------------------------------
workFlow = StateGraph(State)

# Add Nodes
workFlow.add_node("WorkFlow1", firstNode)
workFlow.add_node("WorkFlow2", secondNode)

# Flow Edges (sequential execution: START -> WorkFlow1 -> WorkFlow2 -> END)
workFlow.add_edge(START, "WorkFlow1")
workFlow.add_edge("WorkFlow1", "WorkFlow2")
workFlow.add_edge("WorkFlow2", END)

# Compile
workFlow = workFlow.compile()


# -----------------------------------------------------------------------------
# 2. Run the Workflow
# -----------------------------------------------------------------------------
result1 = workFlow.invoke({"message": "Ramya"})
print("Sequence of Node Creation", result1)


# -----------------------------------------------------------------------------
# 3. Save and Display Graph PNG
# -----------------------------------------------------------------------------
with open("graph2.png", "wb") as f:
    f.write(workFlow.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph2.png"])