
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
node = StateGraph(State)

# Add Nodes
node.add_node("Node Creation", helloNode)

# Flow Edges
node.add_edge(START, "Node Creation")
node.add_edge("Node Creation", END)

# Compile
node = node.compile()


# -----------------------------------------------------------------------------
# 2. Run the Workflow
# -----------------------------------------------------------------------------
result = node.invoke({"message": "from Ireland"})
print("Node creation", result)


# -----------------------------------------------------------------------------
# 3. Save and Display Graph PNG
# -----------------------------------------------------------------------------
with open("graph1.png", "wb") as f:
    f.write(node.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph1.png"])

