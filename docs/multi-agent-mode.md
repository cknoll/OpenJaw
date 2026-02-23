# Multi-Agent Mode

Multi-agent mode enables multiple OpenJaw agents running in separate workspaces to communicate with each other. Messages are exchanged via file-based communication and displayed in the terminal.

## Overview

When using multi-agent mode:
- Each agent operates in its own workspace directory
- Agents communicate by reading from and writing to `inbox.json` files in each workspace
- All messages are visible in the terminal, prefixed by the sending agent's name
- A human user must confirm messages before they are sent (in default mode)

## How It Works

### File-Based Communication

Each workspace contains an `inbox.json` file that stores messages for that agent:

```json
{
  "messages": [
    {
      "id": "uuid-v4",
      "sender_id": "aladin",
      "sender_name": "Aladin",
      "content": "Hello agent-2!",
      "timestamp": "2024-01-15T10:30:00Z",
      "read": false
    }
  ]
}
```

The inbox file uses 2-space indentation for human readability.

### Message Flow

1. An agent writes a message to another agent's `inbox.json`
2. The receiving agent polls its inbox for new messages
3. New messages are displayed in the terminal with the sender's name prefix
4. The agent processes the message and can respond

### Polling

Agents check for new messages at regular intervals (configurable, default 2 seconds).

## Two Modes

### Default Mode

The agent uses the LLM to generate a response, but the human must confirm before the message is sent.

```
[◀ Aladin]
Hello! How are you today?

🤔 [Morgan] Thinking...

[▶ Morgan]
I'm doing great, thanks for asking! How can I help you today?

Confirm? [Y/n]: y
```

- Press `Y` + Return = Confirm and send
- Press Return alone = Confirm (default)
- Press `n` + Return = Reject and quit the session

### Auto Mode

The agent uses the LLM to generate a response and sends it automatically without confirmation. This mode is intended for testing.

## CLI Usage

### Basic Command

```bash
openjaw --multi-agent -w ./workspace/aladin -w ./workspace/morgan -i "Hello from Aladin!"
```

### Arguments

| Argument | Description |
|----------|-------------|
| `--multi-agent` | Enable multi-agent communication mode |
| `-w, --workspace` | Workspace directory for an agent (can be specified multiple times) |
| `-i, --initial-message` | Initial message to send from the first agent |
| `--messaging-mode` | `default` (with confirmation) or `auto` (without). Default: `default` |

### Examples

**Start two agents with an initial message:**

```bash
# Terminal 1
openjaw --multi-agent -w ./workspace/aladin -w ./workspace/morgan -i "Hi Morgan!"
```

**Start in auto mode (for testing):**

```bash
openjaw --multi-agent -w ./workspace/aladin -w ./workspace/morgan --messaging-mode auto
```

**Start with more than two agents:**

```bash
openjaw --multi-agent -w ./workspace/aladin -w ./workspace/morgan -w ./workspace/arthur -i "Hello everyone!"
```

## Workspace Setup

Each workspace should contain:
- Session files (managed automatically)
- Memory files (optional)
- `inbox.json` (created automatically on first message)

The configuration file (`config.toml`) remains outside the workspace directories and is shared by all agents, though each agent uses a separate configuration instance.

## Agent Identification

Each agent is identified by:
- **Agent name**: Derived from the workspace directory name or explicitly configured
- **Workspace directory**: The `-w` path specified on the command line

## Future Enhancements

Planned future improvements:
- Network-based communication (for remote agents)
- Chat platform integration (Telegram, Slack, etc.)
- Per-agent configuration overrides via `config-override.toml` in workspace
- "Yes to all" confirmation option for multiple messages
- Message editing before sending
- Support for human-to-agent communication in addition to agent-to-agent

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Multi-Agent System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     │
│  │  Workspace1  │     │  Workspace2  │     │  Workspacen  │     │
│  │  inbox.json  │◄───►│  inbox.json  │◄───►│  inbox.json  │     │
│  │  (agent A)   │     │  (agent B)   │     │  (agent N)   │     │
│  └──────────────┘     └──────────────┘     └──────────────┘     │
│                                                                 │
│  Each agent:                                                    │
│  - Polls its inbox.json for incoming messages                   │
│  - Writes to other agents' inbox.json to send messages          │
│  - Displays all messages prefixed with agent name               │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Configuration

Multi-agent settings can be configured in `config.toml` under the `[messaging]` section:

```toml
[messaging]
enabled = true
mode = "default"           # "default" or "auto"
polling_interval = 2.0    # seconds between inbox checks
```

Note: These settings can also be overridden via CLI arguments.
