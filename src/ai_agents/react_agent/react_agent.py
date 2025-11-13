# Reasoning and Acting (ReAct) Agent implementation
# Allows LLM to do tool use in a loop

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

# Without reducer
state = {
    "messages": ["Hello!"]
}
update = {
    "messages": ["Nice to meet you!"]
}
new_state = {
    "messages": ["Nice to meet you!"]
}
# With reducer
state = {
    "messages": ["Hello!"]
}
update = {
    "messages": ["Nice to meet you!"]
}
new_state = {
    "messages": ["Hello", "Nice to meet you!"]
}




# Annontated - provides additional context without affecting type itself. ex, email is str but we can use Annotated to provide extra info like format, max length etc.
# email: Annotated[str, MaxLength(50), Regex(r'^[a-z0-9]+@[a-z0-9]+\.[a-z]{2,3}$')]
# email._metadata -> (MaxLength(50), Regex(r'^[a-z0-9]+@[a-z0-9]+\.[a-z]{2,3}$'))

# Sequence - automatically handle state updates for sequences such as by adding new messages to chat history.
# ex. messages: Annotated[List[Union[HumanMessage, AIMessage]], Sequence()]
# messages._metadata -> (Sequence(),)

# Here, we use it to specify that the messages list should be updated using the add_messages
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages] # add_messages metadata to specify how to update messages in state graph for Annontated type


@tool
def add(a: int, b: int) -> int:
    """Add two numbers and return the result as int."""
    return int(a + b)

@tool
def subtract(a: int, b: int) -> int:
    """Subtract two numbers and return the result as int."""
    return int(a - b)

@tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers and return the result as int."""
    return int(a * b)


def process(state: AgentState) -> AgentState:
    system_prompt = SystemMessage(content="""You are my helpful AI assistant. Please answer my query to the best of your ability""")

    response = llm.invoke([system_prompt]+ state["messages"])

    return {"messages": [response]} # ToolMessage will be added to state messages by add_messages reducer; Similar to state["messages"].append(AIMessage(response.content)); add_messages handles merging of messages in state graph


# Conditional edge for looping tool use
def should_continue(state: AgentState) -> str:
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:
        return "end"
    else: 
        return "continue"


def print_stream(stream):
    for s in stream:
        #print(s)
        message = s["messages"][-1]
        if isinstance(message, tuple):
            print(message)
        else:
            print(message.pretty_print())

if __name__ == "__main__":

    load_dotenv()

    tools = [add, subtract, multiply]

    llm = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0).bind_tools(tools)

    # Define nodes
    graph = StateGraph(AgentState)
    graph.add_node("model_call", process)

    tool_node = ToolNode(tools=tools)
    graph.add_node("tool_node", tool_node)

    # Define edges for graph
    graph.add_edge(START, "model_call")
    graph.add_conditional_edges(
        "model_call",
        should_continue,
        {
            "continue": "tool_node",
            "end": END
        }
    )
    graph.add_edge("tool_node", "model_call")

    app = graph.compile()

    inputs = {"messages": [HumanMessage(content="Add 40 and 2, then multiply the result by 10, and finally subtract 15. Also, tell me your name.")]}
    print_stream(app.stream(inputs, stream_mode="values"))

    # Run with conversation history and persistent memory
    # user_input = ""
    # conversation_history: List[Union[HumanMessage, AIMessage]] = []

    # while user_input != "exit":
    #     user_input = input("Enter your message: ")
    #     print(f"You entered: {user_input}")
    #     conversation_history.append(HumanMessage(content=user_input)) # Only remember during the program execution -> Store Vector DB for long term memory (RAG) or store in text file for prototyping
    #     res = app.invoke({"messages": conversation_history}) # context length management needed for long conversations - so many input tokens costly. Ex. Human Message > 5 then remove oldest message
    #     print(res)

    # with open("conversation_history.txt", "w") as f:
    #     for message in conversation_history:
    #         if isinstance(message, HumanMessage):
    #             f.write(f"Human: {message.content}\n")
    #         elif isinstance(message, AIMessage):
    #             f.write(f"AI: {message.content}\n")
    #     print("Conversation history saved to conversation_history.txt")