from typing import Dict, TypedDict, List
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv



class AgentState(TypedDict):
    messages: List[HumanMessage]


def process(state: AgentState) -> AgentState:
    response = llm.invoke(state["messages"])
    print("AI:", response.content)
    return state


if __name__ == "__main__":

    load_dotenv()

    llm = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)

    graph = StateGraph(AgentState)
    graph.add_node("process", process)

    graph.add_edge(START, "process")
    graph.add_edge("process", END)

    app = graph.compile()
    user_input = ""
    
    while user_input != "exit":
        user_input = input("Enter your message: ")
        print(f"You entered: {user_input}")
        res = app.invoke({"messages": [HumanMessage(content=user_input)]})
        print(res)