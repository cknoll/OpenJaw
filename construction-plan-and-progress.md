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

## Bootstrapping

openjaw has the ability to install itself on a machine by
- asking key questions to the user
- running some commands to explore the machine
- connecting to an LLM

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

- Assume that he agent runs on its own (virtual) linux machine
- Whitelist allowed shell commands
- Sandbox file operations to specific directories
- Never expose API keys in logs or output
- Validate all tool inputs

## Ordered Implementation Plan

(noted as unordered list to allow HD to easily change the order, but the order in which it is written matters)

- Configuration loading and validation (config.toml/secrets.toml)
- Logging setup
- CLI interface with proper error handling
- LLM client wrapper with error handling
- Basic tool registry and simple tools (filesystem read/write)
- Conversation history with persistence
- Agent core logic with basic tool execution
- Advanced tools (shell, web, memory)
- Cron integration and scheduling


---

!!TODO-AIDER: The following section was generated by you and I (HD) have added inline answers. Please mark everything which is clear now with a checkmark or ask follow up questions for those items which are still unclear. From the clarified items: Add relevant information to above plan because the review section will be deleted later.

## Critical Review and Remarks


**Architecture Concerns:**
- The project structure shows `bootstrap/` module but it's never explained what this is for
    - HD: I added information above.
- Missing error handling strategy across all components
    - HD: keep it simple. Do sanity checks and raise exceptions when appropriate. Also write proper log messages. use colors for that on the command line. Target audience for now are experienced developers.
- No mention of logging configuration or structured logging
    - HD: use established best practice of the python world (try use standard lib modules, only use third party packages if they are really valuable)
- Security model is too simplistic - need more granular permissions
    - HD: keep it simple for now. openjaw is a unpublished proof of concept. currently it is ok if there are security problems. But add "security-improvements" to the above implementation plan.

?? **Questions for Implementation:**
- Should we support streaming responses from LLMs for better UX?
    - HD: I think this is unnecessary complexity for now. might be added later.
- How do we handle rate limiting from different LLM providers?
    - HD: ignore them for now, just raise proper exceptions if they occur.
- What's the fallback strategy if primary LLM provider is down?
    - HD: will be added later. if it makes sense fallback can be prepared and then raise NotImplementedError
- Should tool execution be sandboxed further (containers, chroot)?
    - HD: no. tools should run on the host machine.

**Configuration Issues:**
- TOML parsing library not mentioned in key technologies
    - HD: I thought this is obvious because its part of the standard lib.
- Need validation schema for config files
    - HD: if you think this is necessary add it where you deem it appropriate. But keep it simple. Note: I manually changed the Ordered Implementation Plan. It might be already covered.
- Missing environment variable override support
    - HD: can be added when necessary.
- No hot-reload capability for config changes
    - HD: can be added when necessary. You can add it to a "nice-to-have list" for future implementation.

**Memory System Concerns:**
- Markdown-based storage might not scale well
    - HD: we do it anyway.
- No indexing or search capability mentioned
    - HD: can be added when necessary. You can add it to a "nice-to-have list" for future implementation.
- Missing memory cleanup/archival strategy
    - HD: can be added when necessary. You can add it to a "nice-to-have list" for future implementation.
- Conversation history could grow unbounded
    - HD: Good point. there should be functionality to extract relevant information from the history. OpenClaw (the project which inspired this one) uses "sessions". Each session starts with the basic prompt (IDENTITY.md, SOUL.md, MEMORY.md etc.) but without the back-and-forth-history of previous conversations. We might need such a mechanism too. Please add it to the above plan.

?? **Tool System Questions:**
- How do we handle tool dependencies (e.g., tool A needs output from tool B)?
    - HD: tool calling should be atomic. e.g. "call tool A and redirect its output to tmp_A_results.txt; use this file as input for tool b.". for simple cases using pipes (in bash) is acceptable.
- Should tools be able to call other tools?
    - HD: if necessary, yes. e.g. it could be meaningful to generate a python-script which runs certain system commands.
- What's the timeout strategy for long-running tools?
    - HD: can be added when necessary. You can add it to a "nice-to-have list" for future implementation.
- How do we handle tool versioning/updates?
    - HD: can be ignored for now.

**Missing Components:**
- Input validation and sanitization
    - HD: add where you think it is necessary but keep it as simple as possible. this is a proof of concept.
- Proper async context management
    - HD: I do not understand what this means and why it is necessary (which problems does it solve/prevent?)
- Graceful shutdown handling
    - HD: add this as general property to the architecture but keep it simple.
- Health checks for external dependencies
    - HD: not necessary for now.
- Metrics and monitoring hooks
    - HD: not necessary for now.
- Plugin system for custom tools
    - HD: not necessary for now.

**Security Additions Needed:**
- Input sanitization for all tool parameters
- Audit logging for all tool executions
- Resource limits (CPU, memory, disk usage)

HD: this comes later (as explained above)

**Scalability Questions:**
- How do we handle multiple concurrent conversations?
- Should we support conversation persistence across restarts?
- What's the strategy for handling large file operations?
- How do we manage memory usage with long conversations?

HD: These questions can be ignored for now. Please add a section "Possible Future Challenges" to the above architecture and add these questions.
