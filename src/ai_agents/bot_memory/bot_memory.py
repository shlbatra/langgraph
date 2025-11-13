import os
from typing import Dict, TypedDict, List, Union
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv



class AgentState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]


def process(state: AgentState) -> AgentState:
    response = llm.invoke(state["messages"])
    state["messages"].append(AIMessage(response.content)) # Append AI response to messages
    print("AI:", response.content)
    print("Current State:", state["messages"])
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
    conversation_history: List[Union[HumanMessage, AIMessage]] = []
    
    # Load existing conversation history if file exists
    if os.path.exists("conversation_history.txt"):
        with open("conversation_history.txt", "r") as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                if line.startswith("Human: "):
                    conversation_history.append(HumanMessage(content=line[7:]))
                elif line.startswith("AI: "):
                    conversation_history.append(AIMessage(content=line[4:]))
        print(f"Loaded {len(conversation_history)} messages from conversation_history.txt")

    while user_input != "exit":
        user_input = input("Enter your message: ")
        print(f"You entered: {user_input}")
        conversation_history.append(HumanMessage(content=user_input)) # Only remember during the program execution -> Store Vector DB for long term memory (RAG) or store in text file for prototyping
        res = app.invoke({"messages": conversation_history}) # context length management needed for long conversations - so many input tokens costly. Ex. Human Message > 5 then remove oldest message
        # print(res)

    with open("conversation_history.txt", "w") as f:
        for message in conversation_history:
            if isinstance(message, HumanMessage):
                f.write(f"Human: {message.content}\n")
            elif isinstance(message, AIMessage):
                f.write(f"AI: {message.content}\n")
        print("Conversation history saved to conversation_history.txt")


# Current State: [HumanMessage(content='Hi, how are you ?'), AIMessage(content="I'm doing well, thanks for asking! As an AI assistant, I don't have feelings in the same way humans do, but I'm functioning properly and ready to help you with any questions or tasks you may have. How can I assist you today?"), 
# HumanMessage(content='My name is Sahil ?'), AIMessage(content="It's nice to meet you, Sahil! I'm an AI assistant created by Anthropic. I don't have a physical form or personal experiences like humans do, but I'm here to help you with any questions or tasks you may have. Please let me know how I can be of assistance."), 
# HumanMessage(content='What is my Name ?',), AIMessage(content='Your name is Sahil, as you told me earlier in our conversation.')]
