import subprocess # creating the mermaid png

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langgraph.graph import MessagesState, StateGraph, START, END

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from Configuration import GROQ_API_KEY


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.6,
    reasoning_format="hidden"
)
response = llm.invoke("Hi")

def call_model(state: MessagesState):
    message = state["messages"]             # Get complete conversation history
    response = llm.invoke(message)
    return {"messages": [response]}         # MessagesState internally uses add_messages reducer.
                                            # Therefore the new AIMessage will be added to the existing list of messages.

workflow = StateGraph(MessagesState)
workflow.add_node("mybot", call_model)
workflow.add_edge(START, "mybot")
workflow.add_edge("mybot", END)

app = workflow.compile()

input = {"messages": [HumanMessage(content="Hi hellow, How are you?")]}
result = app.invoke(input)


# create the out flow png image
with open("graph3.png", "wb") as f:
    f.write(app.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph3.png"])


# *********** understanding the response to print out the vales ****************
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