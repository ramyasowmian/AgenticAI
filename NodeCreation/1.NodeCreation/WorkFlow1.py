
import subprocess # creating the mermaid png
import warnings
from langchain_core._api.deprecation import LangChainPendingDeprecationWarning
warnings.filterwarnings("ignore", category=LangChainPendingDeprecationWarning)
# Scripts can't render inline images, so save the graph as a PNG and open it

from langgraph.graph import StateGraph, START, END
from StateCreation import State, helloNode, firstNode, secondNode

node = StateGraph(State)

node.add_node("Node Creation", helloNode)
node.add_edge(START, "Node Creation")
node.add_edge("Node Creation", END)
node = node.compile()

result = node.invoke({"message": "from Ireland"})
print("Node creation", result)

# create the out flow png image
with open("graph1.png", "wb") as f:
    f.write(node.get_graph().draw_mermaid_png())
    
subprocess.run(["open", "graph1.png"])

