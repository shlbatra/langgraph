from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

llm = init_chat_model(model="anthropic:claude-3-5-sonnet-latest", temperature=0)

class State(TypedDict):
    # Messages have the type "list". The `add_messages` function
    # in the annotation defines how this state key should be updated
    # (in this case, it appends messages to the list, rather than overwriting them)
    messages: Annotated[list, add_messages]

graph_builder = StateGraph(State)

# Build node in the graph
def chatbot(state: State):
    return {"messages": [llm.invoke(state["messages"])]} # return state with new nmessage; new message is added to state


# The first argument is the unique node name
# The second argument is the function or object that will be called whenever
# the node is used.
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

# Compile the graph
graph = graph_builder.compile()

# Get user input
user_input = input("Enter a message: ")

# Invoke the graph by passing state of graph to start with that match with the State type - messages: Annotated[list, add_messages]
state = graph.invoke({"messages": [{"role": "user", "content": user_input}]})

print(state["messages"])
# Print the last message    
print(state["messages"][-1].content)
