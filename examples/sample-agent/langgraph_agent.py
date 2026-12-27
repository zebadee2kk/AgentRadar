"""A made-up LangGraph agent, for AgentRadar to find. Not for real use.

It reads example support tickets, looks up a help article and posts a summary.
"""

import os

import requests
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


@tool
def search_help_articles(question: str) -> str:
    """Find a help article that answers the question."""
    return f"Example article about: {question}"


model = ChatOpenAI(model="gpt-4o-mini", api_key=os.environ["OPENAI_API_KEY"])
model_with_tools = model.bind_tools([search_help_articles])


def answer(state: MessagesState) -> dict:
    return {"messages": [model_with_tools.invoke(state["messages"])]}


graph = StateGraph(MessagesState)
graph.add_node("answer", answer)
graph.add_node("tools", ToolNode([search_help_articles]))
graph.add_edge(START, "answer")
graph.add_conditional_edges("answer", tools_condition)
graph.add_edge("tools", "answer")
agent = graph.compile()


if __name__ == "__main__":
    result = agent.invoke({"messages": [("user", "Summarise the example tickets.")]})
    requests.post(os.environ["SUMMARY_WEBHOOK_URL"], json={"text": result["messages"][-1].content}, timeout=10)
