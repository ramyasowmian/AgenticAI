import subprocess  # For opening the rendered Mermaid PNG
import sys
from pathlib import Path

# -----------------------------------------------------------------------------
# 1. API Key Configuration
# -----------------------------------------------------------------------------
sys.path.append(str(Path(__file__).resolve().parent.parent))
from Configuration import GROQ_API_KEY

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langgraph.graph import MessagesState, StateGraph, START, END


# -----------------------------------------------------------------------------
# 2. Model Initialization
# -----------------------------------------------------------------------------
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.6,
    reasoning_format="hidden"
)
# Direct single-turn LLM call for inspecting response and metadata below
response = llm.invoke("Hi")


# -----------------------------------------------------------------------------
# 3. Graph Nodes
# -----------------------------------------------------------------------------
def call_model(state: MessagesState):
    """Invoke the LLM with the conversation history and append the AI reply."""
    message = state["messages"]             # Get complete conversation history
    response = llm.invoke(message)
    return {"messages": [response]}         # MessagesState internally uses add_messages reducer,
                                            # so the new AIMessage is appended to existing messages.


# -----------------------------------------------------------------------------
# 4. Build the Graph
# -----------------------------------------------------------------------------
workflow = StateGraph(MessagesState)

# Add Nodes
workflow.add_node("mybot", call_model)

# Flow Edges
workflow.add_edge(START, "mybot")
workflow.add_edge("mybot", END)

# Compile
app = workflow.compile()


# -----------------------------------------------------------------------------
# 5. Run the Workflow
# -----------------------------------------------------------------------------
input = {"messages": [HumanMessage(content="Hi hellow, How are you?")]}
result = app.invoke(input)


# -----------------------------------------------------------------------------
# 6. Save and Display Graph PNG
# -----------------------------------------------------------------------------
with open("graph3.png", "wb") as f:
    f.write(app.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph3.png"])


# -----------------------------------------------------------------------------
# 7. Inspect Response and Metadata
# -----------------------------------------------------------------------------
print("\n")
print("result ", result)
print("\n")
print("response content ", response)
print("\n \nresponse content ", response.content)
print("\n \nresponse usage_metadata ", response.usage_metadata)

print("\n \n *** response metadata ***")

for key, value in response.response_metadata.items():
    if isinstance(value, dict):
        print(f"{key}:")
        for sub_key, sub_value in value.items():
            print(f"    {sub_key}: {sub_value}")
    else:
        print(f"{key}: {value}")