**About this document:**

This file is used for human-ai-cooperation. It contains the overall goal the planned intermediate steps, current progress status and useful thoughts. It will be edited both by the human developer ("HD") and by the ai agent.

---

OpenClaw is a node-based personal AI assistant that runs locally on users own devices and integrates with messaging platforms like WhatsApp, Telegram, Slack, Discord, and others. It can perform tasks like browser automation, file operations, and executing shell commands. It also has a connection to cron to be able to schedule tasks, check on changed input data etc.


The HD would like to create a similar (but simpler tool) in Python. Key features: simple, token-efficient, should run with open-source LLMs.


Here's a basic architecture for a Python-based simplified version of an OpenClaw-like system:

## Core Architecture Components

# Simplified OpenClaw-like AI Assistant Architecture (Python)

## Core Components

### 1. CLI Interface
- Command-line chat loop
- User input/output handling
- Session management
- Command parsing (exit, clear, save, etc.)

### 2. AI Agent Core
- LLM Client: Interface to AI API (OpenAI, Anthropic, etc.)
- Prompt Builder: Constructs system prompts with available tools
- Response Parser: Extracts tool calls from AI responses
- Conversation Loop: Manages multi-turn interactions with tool execution

### 3. Tool System
- Tool Registry: Dictionary of available tools
- Tool Executor: Runs tool functions and returns results
- Tool Definitions: JSON schemas for each tool (for function calling)
- Built-in tools:
  - File operations (read, write, list, delete)
  - Shell command execution
  - Web requests (GET, POST)
  - Memory operations (save/retrieve from markdown)

### 4. Memory System
- Conversation History: In-memory list of messages
- Long-term Memory: Markdown files in a memories/ directory
- Memory tools: save_memory, retrieve_memory, list_memories
- Simple key-value storage in .md files

## Project Structure

```
openjaw/
├── pyopenjaw-repo/        # repo for python project
│   ├── src/openjaw/
│   │   ├── __init__.py
│   │   ├── core.py
│   │   ├── cli.py
│   │   ├── release.py
│   │   ├── bootstrap/
│   │   │   ├── __init__.py
│   │   │   └── base.py
│   │   ├── agent/
│   │   │   ├── __init__.py
│   │   │   ├── llm.py             # LLM client wrapper
│   │   │   ├── agent.py           # Main agent logic (conversation loop)
│   │   │   └── prompts.py         # System prompt templates
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── registry.py        # Tool registration and management
│   │   │   ├── executor.py        # Tool execution logic
│   │   │   ├── filesystem.py      # File operation tools
│   │   │   ├── shell.py           # Shell command tools
│   │   │   ├── web.py             # HTTP request tools
│   │   │   └── memory.py          # Memory management tools
│   │   └── memory/
│   │       ├── __init__.py
│   │       ├── base.py
│   │       ├── conversation.py    # Conversation history management
│   │       └── storage.py         # Markdown file operations
│   ├── pyproject.toml
│   ├── README.md
│   ├── config-example.toml
│   ├── secrets-example.toml
├── workspace/             # files which are created/modified by the agent
│   ├── memories/          # Directory for .md mid term memory files
│   │   ├── 2026-02-11.md  # file for a specific day
│   │── AGENTS.md
│   ├── HEARTBEAT.md
│   ├── IDENTITY.md
│   ├── MEMORY.md          # long term memory file
│   ├── SOUL.md
│   ├── USER.md
├── cron/                  # specifications of jobs that should run at specific points in time
├── logs/                  # log files
├── config.toml            # Configuration (settings)
└── secrets.toml           # Configuration (API keys etc)
```

## Key Technologies

- asyncio: Async/await for clean async code
- aiohttp: Async HTTP client for API calls
- openai or anthropic SDK: LLM integration
- pyyaml: Configuration management
- subprocess: Shell command execution
- pathlib: File system operations

## Data Flow

1. User types message in CLI
2. Agent receives message + conversation history
3. Agent constructs prompt with tool definitions
4. LLM returns response (text and/or tool calls)
5. If tool calls present:
   - Executor runs each tool
   - Tool post-processor extracts relevant information from tool results
   - Results added to conversation
   - Agent calls LLM again with tool results
6. Final response displayed to user
7. Conversation history updated
8. Loop continues


## Configuration Examples

!!TODO-AIDER: the config examples should live in the actual toml files (see above project structure). Also the config files should define multiple llm-connections (anthropic, openai, local ollama, ) to simplify switching between providers and models (note that one provider might offer different models).
Your task is to generate the two -example.toml files with the appropriate internal structure.

### config.toml
```toml
[api]
provider = "anthropic"  # or "openai"
model = "claude-sonnet-4-5-20250929"
alias = "sonnet-4-5"

[tools]
enabled = ["filesystem", "shell", "web", "memory"]

[tools.shell]
allowed_commands = ["ls", "pwd", "cat", "grep"]  # whitelist
require_confirmation = true

[memory]
directory = "./memories"
max_file_size = 10000  # characters
```

### secrets.toml
```toml
[api]
api_key = "your-api-key"
```

## Core Classes

### LLMClient
- __init__(api_key, model, provider)
- async chat(messages, tools) -> response
- parse_tool_calls(response) -> list[ToolCall]

### Agent
- __init__(llm_client, tool_registry, conversation_history)
- async run(user_message) -> assistant_response
- async execute_tools(tool_calls) -> list[results]

### ToolRegistry
- register(tool_name, function, schema)
- get_tool(tool_name) -> function
- get_all_schemas() -> list[schema]

### ConversationHistory
- add_message(role, content)
- get_messages(limit=None) -> list[messages]
- clear()
- save_to_file(path)

### MemoryStorage
- save(key, content) -> bool
- retrieve(key) -> content or None
- list_all() -> list[keys]
- delete(key) -> bool

## Tool Definition Example

{
  "name": "read_file",
  "description": "Read contents of a file",
  "parameters": {
    "type": "object",
    "properties": {
      "path": {
        "type": "string",
        "description": "Path to the file"
      }
    },
    "required": ["path"]
  }
}

## Security Considerations

- Assume that he agent runs on its own (virtual) linux machine
- Whitelist allowed shell commands
- Sandbox file operations to specific directories
- Never expose API keys in logs or output
- Validate all tool inputs

## Implementation Order

1. LLM client wrapper (agent/llm.py)
2. Conversation history (memory/conversation.py)
3. Tool registry and executor (tools/)
4. Memory storage (memory/storage.py)
5. Agent core logic (agent/agent.py)
6. CLI interface (main.py)
7. Individual tools (filesystem, shell, web, memory)
