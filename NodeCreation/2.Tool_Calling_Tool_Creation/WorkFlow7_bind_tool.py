import subprocess
import os
import sys
from pathlib import Path

# API Key 
sys.path.append(str(Path(__file__).resolve().parent.parent))
from Configuration import GROQ_API_KEY

# LangChain
from langchain_core.tools import tool 
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq


# Model Initialization
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.6, 
    reasoning_format = "hidden"
) 

# Tool Definition (using docstring for description)
@tool("get_current_weather")
def get_current_weather(city: str) -> str:
    """Get the weather of a city."""
    return f"The weather in {city} is sunny."

# Bind Tool to Model
llm_with_tools = llm.bind_tools([get_current_weather])

# Prompt & Messages list
human_prompt = [HumanMessage(content="What is the weather like in Chennai?")]

# Turn 1: Model request a tool call
ai_response = llm_with_tools.invoke(human_prompt)
human_prompt.append(ai_response)

print("\n")
print(" display response: ", ai_response) 
print("\n tool calls: ", ai_response.tool_calls)
