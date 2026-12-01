
import subprocess # creating the mermaid png
import warnings
from langchain_core._api.deprecation import LangChainPendingDeprecationWarning
warnings.filterwarnings("ignore", category=LangChainPendingDeprecationWarning)
# Scripts can't render inline images, so save the graph as a PNG and open it

from langgraph.graph import StateGraph, START, END
from StateCreation import State, helloNode, firstNode, secondNode

workFlow = StateGraph(State)
workFlow.add_node("WorkFlow1", firstNode)
workFlow.add_node("WorkFlow2", secondNode)

workFlow.add_edge(START, "WorkFlow1")
workFlow.add_edge("WorkFlow1", "WorkFlow2")
workFlow.add_edge("WorkFlow2", END)
workFlow = workFlow.compile()

result1 = workFlow.invoke({"message": "Ramya"})
print("Sequence of Node Creation", result1)


# create the out flow png image
with open("graph2.png", "wb") as f:
    f.write(workFlow.get_graph().draw_mermaid_png())
    
subprocess.run(["open", "graph2.png"])