import json 
from typing import Annotated, TypedDict
from langchain_openai import ChatOpenAI
from langchain_core.messages import (
    BaseMessage, 
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
import agent 

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

llm = ChatOpenAI(
    model=agent.MODEL, 
    base_url = "http://localhost:1234/v1",
    api_key = "lm-studio",
    temperature = 0.2,
    timeout = 60,
)

llm_with_tools = llm.bind_tools(agent.tools)

def call_model(state: AgentState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

def execute_tools(state: AgentState):
    last_message = state["messages"][-1]
    results = []

    for tool_call in last_message.tool_calls:
        name = tool_call["name"]
        args = tool_call["args"]

        function = agent.functions.get(name)

        if function is None:
            result = {"error": "Tool not allowed."}
        else:
            try:
                result = function(args)
            except Exception as exc:
                result = {"error": f"Tool execution failed: {exc}"}

        results.append(
            ToolMessage(
                content = json.dumps(result, ensure_ascii=False, default=str),
                tool_call_id = tool_call["id"],
            )
        )
    return {"messages": results}

def route_after_model(state: AgentState):
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "execute_tools"

    return END

builder = StateGraph(AgentState)

builder.add_node("call_model", call_model)
builder.add_node("execute_tools", execute_tools)

builder.add_edge(START, "call_model")
builder.add_conditional_edges(
    "call_model",
    route_after_model,
    {
        "execute_tools": "execute_tools",
        END: END,
    },
)
builder.add_edge("execute_tools", "call_model")

graph = builder.compile()

if __name__ == "__main__":
    print("LangGraph local agent ready.")
    print("Type 'exit' to quit.")

    system_message = SystemMessage(content = agent.SYSTEM_PROMPT)

    while True:
        prompt = input("\nYou: ").strip()

        if prompt.lower() in ("exit", "quit"):
            break 

        if not prompt:
            continue

        result = graph.invoke(
            {
                "messages": [
                    system_message,
                    HumanMessage(content=prompt)
                ]
            },
            config = {"recursion_limit": 25},
        )

        print("\nAgent:", result["messages"][-1].content)