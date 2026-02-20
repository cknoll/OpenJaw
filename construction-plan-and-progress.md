**About this document:**

This file is used for human-ai-cooperation. It contains the overall goal the planned intermediate steps, current progress status and useful thoughts. It will be edited both by the human developer ("HD") and by the ai agent.


Before the actual construction plan the following general rules for you (aider) should be established (like an AGENTS.md file):

- if you generate files, please look if they are present and ask me (HD) to add them to the context if necessary.
- generate tests in a separate run. e.g. generate the ordinary code, then ask "Should I generate a unittest for this?"
- do not run commands (apart from git commits), but print them for me to copy them.
- do not change too much in one run. If you think it will be too much make a suggestion how to split up the task and then process it stepwise.
- you can assume the python project to be installed with `pip install -e .`
- honor the DRY-principle: Don't repeat yourself. E.g. try to avoid redundant data for unittests and config-examples.
- prevent space-chars on empty lines.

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
│   ├── tests/                      # see below
│   └── docs/                       # see below
├── sessions/              # files to persistently store session histories.
│   ├── 20260214-123456-c3fa.json
│   └── 20260214-123809-41c8.json
├── workspace/             # files which are created/modified by the agent
│   ├── memories/          # Directory for .md mid term memory files
│   │   ├── LESSONS_LEARNED.md
│   │   └── 2026-02-11.md  # file for a specific day
│   ├── AGENTS.md
│   ├── HEARTBEAT.md
│   ├── IDENTITY.md
│   ├── SOUL.md
│   └── USER.md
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

## Test Strategy

### Testing Framework
- **pytest**: Primary testing framework
- **pytest-asyncio**: For testing async functions
- **unittest.mock**: For mocking external dependencies

### Test Categories

#### 1. Unit Tests (No External Dependencies)
- **Configuration**: Test TOML parsing, validation, defaults
- **Tool Registry**: Test tool registration, schema validation
- **Conversation History**: Test message storage, retrieval, limits
- **Memory Storage**: Test markdown file operations (using temp directories)
- **Prompt Building**: Test system prompt construction
- **Response Parsing**: Test tool call extraction from mock LLM responses

#### 2. Integration Tests (Mocked External Services)
- **LLM Client**: Mock API responses, test error handling
- **Tool Execution**: Mock tool results, test execution flow
- **Agent Core**: Mock LLM responses with tool calls, test full conversation loop

#### 3. Tool Tests (Isolated Environment)
- **Test Data Directory**: `tests/test_data/` with sample files
- **Temporary Directories**: Use `pytest.tmp_path` for file operations
- **Shell Commands**: Whitelist safe commands for testing (`echo`, `ls`, `pwd`)
- **Web Tools**: Mock HTTP responses using `responses` library

### Test Structure
```
tests/
├── __init__.py
├── conftest.py              # pytest fixtures and configuration
├── test_config.py           # Configuration loading tests
├── test_core.py             # Agent core logic tests
├── test_tools/
│   ├── __init__.py
│   ├── test_registry.py     # Tool registry tests
│   ├── test_filesystem.py   # File operation tests
│   ├── test_shell.py        # Shell command tests (safe commands only)
│   ├── test_web.py          # HTTP request tests (mocked)
│   └── test_memory.py       # Memory operation tests
├── test_agent/
│   ├── __init__.py
│   ├── test_llm.py          # LLM client tests (mocked)
│   ├── test_agent.py        # Agent conversation loop tests
│   └── test_prompts.py      # Prompt building tests
├── test_memory/
│   ├── __init__.py
│   ├── test_conversation.py # Conversation history tests
│   └── test_storage.py      # Markdown storage tests
└── test_data/               # Sample files for testing
    ├── sample.txt
    ├── sample.json
    └── memories/
        └── test_memory.md
```

### Mock Strategy for LLM Calls
- **Limit Real API Calls**: All LLM interactions mocked unless explicitly allowed via env var or command line
- **Response Templates**: Pre-defined mock responses for different scenarios
- **Tool Call Mocking**: Mock responses that include tool calls
- **Error Scenarios**: Mock rate limits, API errors, malformed responses

### Test Fixtures (conftest.py)
- `temp_workspace`: Temporary directory for file operations
- `mock_llm_client`: Mocked LLM client with configurable responses
- `sample_config`: Valid configuration for testing
- `tool_registry`: Pre-populated tool registry for tests

### Running Tests
```bash
# All tests (except those with external api calls)
pytest

# All tests (including those with external api calls)
pytest --allow-api-calls

# Specific test categories
pytest tests/test_tools/
pytest tests/test_agent/

# With coverage
pytest --cov=src/openjaw

# Verbose output
pytest -v
```

### Test Guidelines
- **Isolation**: Each test runs in isolation with fresh fixtures
- **No Side Effects**: Tests don't modify global state or real files
- **Fast Execution**: All tests should complete quickly (no real API calls)
- **Deterministic**: Tests produce consistent results across runs

## Documentation Strategy

OpenJaw follows a minimalist documentation approach using only Markdown files. The documentation should be comprehensive enough for developers and AI agents to understand, bootstrap, use, debug, and improve the system.

### Documentation Structure

```
docs/
├── README.md              # Main project overview (symlink to root README.md)
├── GETTING_STARTED.md     # Quick start guide and installation
├── CONFIGURATION.md       # Configuration file documentation
├── TOOLS.md               # Available tools and how to add new ones
├── ARCHITECTURE.md        # System architecture and design decisions
├── TROUBLESHOOTING.md     # Common issues and debugging guide
└── DEVELOPMENT.md         # Development setup and contribution guide
```

### Documentation Principles

- **Self-Contained**: Each document should be readable independently (but redundancy should be avoided)
- **Example-Driven**: Include practical examples for all concepts
- **AI-Friendly**: Use clear structure and consistent formatting for AI parsing
- **Version-Controlled**: All docs in git, updated with code changes
- **Minimal Maintenance**: Avoid duplicating information from code comments

### Content Guidelines

#### GETTING_STARTED.md
- Installation instructions (`pip install -e .`)
- Basic configuration setup (copying example files)
- First run walkthrough
- Common initial commands

#### CONFIGURATION.md
- Complete config.toml and secrets.toml reference
- Provider-specific setup (OpenAI, Anthropic, Ollama)
- Environment variable overrides
- Configuration validation

#### TOOLS.md
- Built-in tool reference with examples
- Tool development guide
- Security considerations for tools
- Tool troubleshooting

#### ARCHITECTURE.md
- High-level system overview
- Component interaction diagrams (ASCII art)
- Data flow explanations
- Design decision rationale

#### TROUBLESHOOTING.md
- Common error messages and solutions
- Debug mode activation
- Log file locations and interpretation
- Performance issues

#### DEVELOPMENT.md
- Development environment setup
- Testing strategy and commands
- Code style guidelines (black formatting)
- Contribution workflow

### Maintenance Strategy

- **Code-First**: Documentation follows code changes, not leads them
- **Issue-Driven**: Add documentation when users encounter problems
- **Regular Review**: Check docs during major version updates
- **Community Input**: Accept documentation improvements via issues/PRs

### Format Standards

- Use standard Markdown syntax (compatible with GitHub)
- Include code blocks with language specification
- Use consistent heading hierarchy
- Add table of contents for longer documents
- Include cross-references between related documents

## Ordered Implementation Plan

(noted as unordered list to allow HD to easily change the order, but the order in which it is written matters)

- Configuration loading and validation (config.toml/secrets.toml)
    - Status: done.
- Logging setup with colored CLI output
    - Status: done.
- CLI interface with proper error handling
    - Status: done for now.
- Bootstrapping procedure
    - Status: done for now.
- LLM client wrapper with prompt assembly.
    - Status: done for now.
- Basic tool registry and simple tools (filesystem read/write)
    - Status: done for now.
- Conversation history with persistence and session management
- Spawning Sub-agents for a specific task
- Advanced tools (web, memory)
- Security improvements (input validation, audit logging)
- Cron integration and scheduling

**Note**: Unit tests and docs should be written alongside each component during implementation (but in a separate aider-run).

---

## Progress Notes

(This section hosts notes on how the implementation progresses and what are current challenges. See also status remarks in the "Ordered Implementation Plan").
