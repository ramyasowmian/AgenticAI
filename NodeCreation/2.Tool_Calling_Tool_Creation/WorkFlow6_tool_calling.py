import subprocess
import os
from langchain_core.tools import tool


# -----------------------------------------------------------------------------
# 1. @tool Decorator - Basic LangChain Tool
# -----------------------------------------------------------------------------
@tool
def add_basic(a: int, b: int) -> int:
    """Add two number """
    return a + b

result_add_basic = add_basic.invoke({"a": 40, "b": 60})

print("\n")
print("@tool")
print("Add number add_basic name: ", add_basic.name)
print("Add number add_basic desc: ", add_basic.description)
print("Add number add_basic result: ",result_add_basic)


# -----------------------------------------------------------------------------
# 2. @tool Decorator - Custom Tool Name
# -----------------------------------------------------------------------------
@tool("addition")
def add_basic_addition(a: int, b: int) -> int:
    """Add two number """
    return a + b

result_add_basic_addition = add_basic.invoke({"a": 40, "b": 60})

print("\n")
print("@tool(addition)")
print("Add number add_basic_addition name: ", add_basic_addition.name)
print("Add number add_basic_addition desc: ", add_basic_addition.description)
print("Add number add_basic_addition result: ", result_add_basic_addition)


# -----------------------------------------------------------------------------
# 3. @tool Decorator - Custom Name, Description, and return_direct
# -----------------------------------------------------------------------------
@tool(
    "addition", 
    description="It will add the two integer value", 
    return_direct= False
)
def multiply_with_option(a, b): 
    """Multiply the two inputs (custom tool metadata demo)."""
    return a * b

result_multiply_with_option = multiply_with_option.invoke({"a": "Ramya", "b": 10})

# name , description values all are comming from tool only without adding the tool if you call will ge the error
print("\n")
print("@tool(addition, description, return_direct)")
print("Add number multiply_two_int name: ", multiply_with_option.name)
print("Add number multiply_two_int desc: ", multiply_with_option.description)
print("Add number multiply_two_int result: ",result_multiply_with_option)

from pydantic import BaseModel, Field, ValidationError


# -----------------------------------------------------------------------------
# 4. @tool Decorator with Pydantic args_schema
# -----------------------------------------------------------------------------
# args_schema.model_json_schema(), model_json_schema() - is part of Pydantic

# Schema
class CalculatorInputTest(BaseModel):
    """Pydantic input schema for the multiply tool."""
    a: int = Field(description="first interger")
    b: int = Field(description="second integer")

@tool(args_schema=CalculatorInputTest)
def multiply(a: int, b: int) -> int: 
    """ Multiply two numbers"""
    return a * b

print("\n")
print("@tool(args_schema=CalculatorInputTest)")
print("multiply : ",multiply.args_schema.model_json_schema())


# -----------------------------------------------------------------------------
# 5. @tool Decorator with parse_docstring=True
# -----------------------------------------------------------------------------
@tool(parse_docstring=True)
def search_with_docstring(query: str, limit: int) -> str:
    """
    Search documents.

    Args:
        query: Search query entered by the user.
        limit: Maximum number of results. 
    """ 
    return f"Searching for '{query}' with limit = '{limit}'"

print("\n")
print("@tool(parse_docstring=True)") 
print("\n***** Args schema *****************\n")
print(search_with_docstring.args_schema.model_json_schema())
print("\n****** Args schema **************** \n\n")


# -----------------------------------------------------------------------------
# 6. @tool Decorator with Async Execution (asyncio + .ainvoke())
# -----------------------------------------------------------------------------
# @tool and .ainvoke() - LangChain
# asyncio, asyncio.run(), asyncio.sleep() - of Python's standard library 
import asyncio

@tool 
async def get_data_async(url: str) -> str:
    """ Fetch data asynchrously """
    await asyncio.sleep(0.1)
    return f"data from {url} "

async def main():
    """Run the async tool invocation demo."""
    asyncio_result = await get_data_async.ainvoke({"url": "https://example.com"})

    print("\n ***** asyncio *****************\n")
    print(" asyncio_result", asyncio_result)
    print("\n ****** asyncio **************** \n\n")

asyncio.run(main())


# -----------------------------------------------------------------------------
# 7. @tool Decorator with LangGraph ToolRuntime
# -----------------------------------------------------------------------------
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, ToolRuntime
from langchain_core.messages import AIMessage

class RunTimeState(MessagesState):
    """LangGraph state carrying the current question for runtime tool access."""
    question: str   

@tool
def read_question_from_runtime(runtim: ToolRuntime) -> str:
    """ Read the current question from LangGraph state """
    return runtim.state["question"]


def create_demo_tool_call(state: RunTimeState):
    """Emit a synthetic AIMessage with tool_calls to trigger ToolNode."""
    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls = [
                    {
                        "name": "read_question_from_runtime",
                        "args": {},
                        "id": "demo_call_1",
                        "type": "tool_call"
                    }
                ],
            )
        ]
    }

# Build and compile the ToolRuntime demo graph
runtime_builder = StateGraph(RunTimeState)
runtime_builder.add_node("Create_call", create_demo_tool_call)
runtime_builder.add_node("Node_tool", ToolNode([read_question_from_runtime]))
runtime_builder.add_edge(START, "Create_call")
runtime_builder.add_edge("Create_call","Node_tool")
runtime_builder.add_edge("Node_tool", END)

runtime_graph = runtime_builder.compile()

runtime_result = runtime_graph.invoke(
    {   
        "question": "what is graph", 
        "messages": [],
    }
)

# Save and display the rendered Mermaid graph PNG
# langchain_core re-enables its warnings on import, so filter after importing it
with open("graph6.png", "wb") as f:
    f.write(runtime_graph.get_graph().draw_mermaid_png())

subprocess.run(["open", "graph6.png"])

print("Tool result:", runtime_result["messages"][-1].content)
print("Tool result:", runtime_result)


# -----------------------------------------------------------------------------
# 8 & 9. LangChain Tool Constructor & Tool.from_function()
# -----------------------------------------------------------------------------
# Single string: "query"
# Schema Validation: none Pydantic
from langchain_core.tools import Tool 
                                      
def simple_search_function(query: str) -> str: 
    """Return a mock search string for the given query."""
    return f"searching for {query}"

# 8. Tool Constructor - LangChain
search_tool = Tool(
    func = simple_search_function,
    name = "simple_search",
    description = "Search for information",
)

# 9. Tool Constructor - LangChain
search_tool1 = Tool.from_function(
    func=simple_search_function,
    name="simple_search",
    description="Search information.",
)

print("\n")
print("Tool Constructor LangChain ")
print("Tool args schema: ", search_tool.args_schema)
print("Execution result:", search_tool.invoke("Agentic AI"))
print("Execution result:", search_tool1.invoke("Agentic AI"))


# -----------------------------------------------------------------------------
# 10. LangChain StructuredTool.from_function()
# -----------------------------------------------------------------------------
# dict :"query"
# Schema Validation: none Pydantic
from langchain_core.tools import StructuredTool 
                                                
# 10. StructuredTool.from_function()
def calculate_tax(income: float, tax_rate: float) -> float:
    """Calculate total tax from income and tax rate."""
    return income * tax_rate

tax_tool =  StructuredTool.from_function(
    func = calculate_tax,
    name="calculate_tax",
    description="Calculate tax for given income and tax rate",
)
tax_result = tax_tool.invoke(
    {"income": 100000.0, "tax_rate": 0.15}
)

test = calculate_tax(100000.0, 0.15)
print("test", test) 

print("\n")
print("Tool Constructor LangChain ")
print("Tool args schema: ", tax_tool.args_schema)
print("Tax result: ", tax_result)
print("Tax result: ", test)


