# LangGraph Tutorial & Agent Implementations

A comprehensive collection of LangGraph examples and agent implementations demonstrating various patterns and use cases for building AI agents and workflows.

## 📁 Repository Structure

```
src/
├── LanggraphTutorial/          # Basic LangGraph tutorials and examples
│   ├── main.py                 # Main tutorial implementation
│   ├── simple.py               # Simple workflow example
│   └── *.png                   # Output visualizations
│
├── ai_agents/                  # Advanced AI agent implementations
│   ├── bot_memory/             # Memory-enabled chatbot
│   │   ├── bot_memory.py
│   │   └── conversation_history.txt
│   ├── drafter/                # Document drafting agent
│   │   ├── drafter.py
│   │   └── rescheduled_interview_email.txt
│   ├── rag/                    # RAG (Retrieval-Augmented Generation) agent
│   │   ├── rag_agent.py
│   │   ├── Stock_Market_Performance_2024.pdf
│   │   └── db/                 # Vector database files
│   ├── react_agent/            # ReAct pattern implementation
│   │   └── react_agent.py
│   └── simple_bot/             # Basic conversational bot
│       ├── simple_bot.py
│       └── simple_bot.ipynb
│
├── basic_agents/               # Fundamental agent patterns
│   ├── conditional_agent/      # Conditional logic workflows
│   ├── helloworld_agent/       # Getting started example
│   ├── looping_agent/          # Iterative workflows
│   ├── multi_input_agent/      # Multiple input handling
│   └── sequential_agent/       # Sequential task execution
│
└── important_types.py          # Shared type definitions
```

## 🚀 Features

### AI Agents
- **RAG Agent**: Retrieval-augmented generation with vector database integration
- **ReAct Agent**: Reasoning and acting pattern implementation
- **Bot Memory**: Conversational agent with persistent memory
- **Document Drafter**: Automated document generation and editing
- **Simple Bot**: Basic conversational interface

### Basic Patterns
- **Sequential Processing**: Step-by-step workflow execution
- **Conditional Logic**: Decision-making workflows
- **Looping Mechanisms**: Iterative task processing
- **Multi-Input Handling**: Complex input processing patterns
- **Hello World**: Basic LangGraph introduction

## 📋 Prerequisites

- Python 3.8+
- LangGraph library
- Environment variables for API keys