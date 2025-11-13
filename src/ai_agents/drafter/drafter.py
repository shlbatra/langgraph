# Speed up drafting docs, emails, etc. with AI assistance.
# Human provide continous feedback and Agent stop when human happy with draft.
# System fast and able to save drafts

from typing import Dict, TypedDict, List, Union, Annotated, Sequence
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage 
from langchain_core.messages import AIMessage
from langchain_core.messages import BaseMessage # foundation class for all message types
from langchain_core.messages import ToolMessage # Passes data back to LLM after it calls a tool such as content and tool_call_id
from langchain_core.messages import SystemMessage # System level instructions to LLM
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool # Tool interface for defining tools that LLM can use
from langgraph.graph.message import add_messages # Reducer function to merge new data to current state, without it, updates would overwrite existing data
from langgraph.prebuilt import ToolNode
from dotenv import load_dotenv


# Injected State using Global Variable for LLM or Commands or Interrupts -> all tools update global variable
document_content = ""

def print_messages(messages):
    """Function I made to print the messages in a more readable format"""
    if not messages:
        return
    
    for message in messages[-3:]:
        if isinstance(message, ToolMessage):
            print(f"\n🛠️ TOOL RESULT: {message.content}")


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages] # add_messages metadata to specify how to update messages in state graph for Annontated type


@tool
def update_tool(content: str) -> str:
    """Update the document content with new content provided by the user."""
    global document_content
    document_content = content
    return "Document content updated." 

@tool
def save_tool(filename: str) -> str:
    """Save the current document content to a file.
    Args:
        filename (str): The name of the file to save the content to."""
    
    global document_content
    
    if not filename.endswith(".txt"):
        filename += ".txt"

    try: 
        with open(filename, "w") as f:
            f.write(document_content)
        return f"Document content saved to {filename}."
    except Exception as e:
        return f"Failed to save document content: {str(e)}"


def our_agent(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content=f"""
    You are Drafter, a helpful writing assistant. You are going to help the user update and modify documents.
    
    - If the user wants to update or modify content, use the 'update' tool with the complete updated content.
    - If the user wants to save and finish, you need to use the 'save' tool.
    - Make sure to always show the current document state after modifications.
    
    The current document content is:{document_content}
    """)

    if not state["messages"]:
        user_input = "I'm ready to help you update a document. What would you like to create?"
        user_message = HumanMessage(content=user_input)

    else:
        user_input = input("\nWhat would you like to do with the document? ")
        print(f"\n👤 USER: {user_input}")
        user_message = HumanMessage(content=user_input)

    all_messages = [system_prompt] + list(state["messages"]) + [user_message] # user message has the new updates
    response = llm.invoke(all_messages)

    # Print response and any tool calls
    print(f"\n🤖 AI: {response.content}")
    if hasattr(response, "tool_calls") and response.tool_calls:
        print(f"🔧 USING TOOLS: {[tc['name'] for tc in response.tool_calls]}")

    return {"messages": list(state["messages"]) + [user_message, response]}

def should_continue(state: AgentState) -> str:
    """Decide whether to continue or end based on tool calls in the last message."""
    messages = state["messages"]
    
    if not messages:
        return "continue"
    
    # look for most recent tool message
    for message in reversed(messages):
        # check if tool message resulting from save
        if isinstance(message, ToolMessage) and  "saved" in message.content.lower() and "document" in message.content.lower():
            return "end"
    
    return "continue"

if __name__ == "__main__":
    
    load_dotenv()
    llm = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0)
    tools = [update_tool, save_tool]
    llm = llm.bind_tools(tools)

    # create graph

    graph = StateGraph(AgentState)
    graph.add_node("agent_node", our_agent)
    graph.add_node("tools", ToolNode(tools=tools))

    graph.add_edge(START, "agent_node")
    graph.add_edge("agent_node", "tools")
    graph.add_conditional_edges("tools", should_continue, {"continue": "agent_node", "end": END})

    app = graph.compile()


    state = {"messages": []} # Provide history of messages to start with
    print("Welcome to Drafter! ")
    for step in app.stream(state, stream_mode="values"):
        if "messages" in step:
            state["messages"] = step["messages"]    
            print_messages(state["messages"])

    print("\nThank you for using Drafter. Goodbye!")