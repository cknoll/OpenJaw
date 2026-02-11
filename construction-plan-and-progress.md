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
- tomllib: TOML configuration parsing (Python 3.11+)
- subprocess: Shell command execution
- pathlib: File system operations
- logging: Standard library logging with colored output for CLI

## Bootstrapping

The `bootstrap/` module provides openjaw's ability to install itself on a machine by:
- asking key questions to the user
- running some commands to explore the machine
- connecting to an LLM
- setting up initial configuration files
- creating workspace directory structure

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


## Configuration

Configuration is split into two files:
- `config.toml`: General settings, tool configuration, and LLM provider definitions
- `secrets.toml`: API keys and sensitive information (never commit to version control)

See `config-example.toml` and `secrets-example.toml` for complete configuration examples with multiple LLM providers (Anthropic, OpenAI, Ollama) and model definitions.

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

- Assume that the agent runs on its own (virtual) linux machine
- Whitelist allowed shell commands
- Sandbox file operations to specific directories
- Never expose API keys in logs or output
- Validate all tool inputs
- Input sanitization for tool parameters
- Audit logging for all tool executions
- Graceful shutdown handling for interrupted operations

Note: Security improvements will be added incrementally as this is a proof of concept.

## Session Management

OpenJaw uses a session-based approach similar to OpenClaw:
- Each session starts fresh with basic prompts (IDENTITY.md, SOUL.md, MEMORY.md)
- Previous conversation history is not carried over between sessions
- Relevant information from previous sessions is extracted and stored in memory files
- This prevents unbounded conversation history growth


## Tool System Design

Tools should be atomic operations. For complex workflows:
- Use intermediate files (e.g., "call tool A and redirect output to tmp_A_results.txt; use this file as input for tool B")
- Simple cases can use bash pipes
- Tools can call other tools when necessary (e.g., generating Python scripts that run system commands)

## Possible Future Challenges

The following items are noted for future consideration but not part of the initial implementation:

**Nice-to-Have Features:**
- Environment variable override support for configuration
- Hot-reload capability for config changes
- Memory indexing and search capability
- Memory cleanup/archival strategy
- Tool timeout strategy for long-running operations
- Streaming responses from LLMs for better UX

**Scalability Considerations:**
- How to handle multiple concurrent conversations
- Conversation persistence across restarts
- Strategy for handling large file operations
- Memory usage management with long conversations

**Advanced Features:**
- LLM provider fallback strategies
- Health checks for external dependencies
- Metrics and monitoring hooks
- Plugin system for custom tools
- Resource limits (CPU, memory, disk usage)

## Ordered Implementation Plan

(noted as unordered list to allow HD to easily change the order, but the order in which it is written matters)

- Configuration loading and validation (config.toml/secrets.toml)
- Logging setup with colored CLI output
- CLI interface with proper error handling
- LLM client wrapper with error handling and rate limit exception handling
- Basic tool registry and simple tools (filesystem read/write)
- Conversation history with persistence and session management
- Agent core logic with basic tool execution
- Advanced tools (shell, web, memory)
- Cron integration and scheduling
- Security improvements (input validation, audit logging)


---

## Progress Notes

(this section hosts notes on how the implementation progresses and what are current challenges.)

---

!!TODO-AIDER: Currently there is no test strategy defined. I think the project might be difficult to test because tests should not consume paid tokens, and tool-callings must run in a separate way (at least in a separate directory, with their own test-data). Nevertheless there should be unittests. I want pytest to be used for this. There is already a dummy python file for this. Please add a simple but viable test strategy to the above architecture plan.
