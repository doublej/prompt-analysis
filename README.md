# Iterative Briefing Extraction

Extract comprehensive project briefings from Claude Code session history using iterative LLM processing.

## The Problem

After working on a project across many Claude Code sessions, valuable knowledge is scattered across hundreds of messages:
- Tech stack decisions
- Design preferences
- User corrections ("no, don't do X")
- Workflow rules
- Feature requirements

This knowledge is trapped in conversation history and gets lost when starting new sessions.

## The Solution

Process history in chunks, building up a briefing document that grows with each iteration.

**Key insight:** Each LLM call receives:
1. The current briefing (what we know so far)
2. A small batch of new events to process
3. Instructions to output an UPDATED briefing

Each call is a **fresh session** with no memory. The briefing document IS the memory.

## Quick Start

```bash
# Install SDK
pip install claude-agent-sdk

# Run with your timeline (single call for small histories)
python iterative_briefing.py --timeline events.json -c 999 -m sonnet

# Iterative for large histories
python iterative_briefing.py --timeline events.json -c 10 -m haiku
```

## Prerequisites

1. **Claude Agent SDK**: `pip install claude-agent-sdk`
2. **ANTHROPIC_API_KEY** environment variable set
3. **A timeline JSON file** - See format below

## Timeline Format

Create a JSON file with chronological events:

```json
[
  {
    "type": "message",
    "timestamp": "2025-12-09T02:39:14.668Z",
    "content": "Build a kanban board with drag-drop..."
  },
  {
    "type": "message",
    "timestamp": "2025-12-09T02:45:00.000Z",
    "content": "Use Svelte 5 runes, NOT stores. No Tailwind - use CSS variables."
  },
  {
    "type": "message",
    "timestamp": "2025-12-09T03:10:00.000Z",
    "content": "NO that shadow is too heavy, make it subtle like Apple"
  },
  {
    "type": "ticket_created",
    "timestamp": "2025-12-09T03:15:00.000Z",
    "id": "PROJ-001",
    "title": "Add dark mode toggle",
    "description": "User should be able to switch themes via button in header"
  },
  {
    "type": "message",
    "timestamp": "2025-12-09T03:30:00.000Z",
    "content": "The flying card animation is perfect, keep it!"
  },
  {
    "type": "ticket_created",
    "timestamp": "2025-12-09T04:00:00.000Z",
    "id": "PROJ-002",
    "title": "Keyboard navigation",
    "description": "Arrow keys to move between cards, Enter to open, Escape to close"
  }
]
```

Supported event types:
- `message` - User messages (requires `content`)
- `ticket_created` / `bead_created` - Issue creation (requires `title`, optional `description`)
- `ticket_closed` / `bead_closed` - Skipped automatically

## Example Output

From the timeline above, the script produces a briefing like:

```markdown
# Project Briefing

## Project Identity & Purpose
Kanban board application with drag-and-drop issue management.

## Tech Stack & Architecture
- Svelte 5 with runes ($state, $derived, $effect)
- CSS variables for theming (no Tailwind)

## Design Philosophy & Preferences
- Apple-inspired aesthetics
- Subtle shadows (not heavy)
- Flying card animation for drag-drop feedback

## Explicit Rejections
- **NO Svelte stores** - Use runes instead
- **NO Tailwind CSS** - Use CSS variables
- **NO heavy shadows** - Keep subtle like Apple

## Positive Feedback (Preserve These)
- Flying card animation - user said "perfect, keep it!"

## Features & End Goals
- **Dark mode toggle**: Switch themes via button in header
- **Keyboard navigation**: Arrow keys between cards, Enter to open, Escape to close
```

## Options

| Flag | Short | Description |
|------|-------|-------------|
| `--timeline` | `-i` | Path to timeline JSON (required) |
| `--chunk-size` | `-c` | Events per chunk (default: 10, use 999 for single call) |
| `--seed` | `-s` | Starting briefing file (use `-` for stdin/clipboard) |
| `--start-event` | `-e` | Skip first N events |
| `--start-chunk` | `-n` | Resume from chunk N |
| `--model` | `-m` | Model: sonnet, opus, haiku |
| `--output` | `-o` | Output file path |

## Examples

```bash
# Process all history in one call (fast, <15K tokens)
python iterative_briefing.py -i timeline.json -c 999

# Iterative with Haiku (cheapest)
python iterative_briefing.py -i timeline.json -c 25 -m haiku

# Resume from existing briefing
python iterative_briefing.py -i timeline.json -s BRIEFING.md -e 100

# Pipe from clipboard (macOS)
pbpaste | python iterative_briefing.py -i timeline.json -s -
```

## How It Works

1. Load timeline JSON
2. Filter out noise (closed tickets, empty messages)
3. Split into chunks
4. For each chunk:
   - Send current briefing + new events to LLM
   - LLM returns updated briefing
   - Save progress
5. Output final briefing

## Output Categories

The briefing extracts:
- **Project Identity & Purpose** - What is this?
- **Tech Stack & Architecture** - How is it built?
- **Design Philosophy** - Visual/UX preferences
- **Explicit Rejections** - What NOT to do (gold!)
- **Positive Feedback** - What to preserve
- **Workflow Rules** - How to work on this project
- **Features & End Goals** - What each feature should do

## Key Principles

**Focus on End Goals**
- Don't track "this is broken"
- Capture what features SHOULD do when complete

**Track Rejections Explicitly**
- User corrections are gold
- "Don't use Tailwind" matters as much as "use CSS variables"

**Filter Aggressively**
- Not every message contains knowledge
- Skip ticket closures (redundant)

## Creating Your Timeline

### From Claude Code Sessions

Ask Claude Code:
```
Use session analyzer to scan all sessions and extract user messages to user_messages.json
```

### From Issue Tracker

```bash
bd list --json > beads_issues.json
```

### Merge and Sort

```python
import json
from datetime import datetime

messages = json.load(open('user_messages.json'))
issues = json.load(open('beads_issues.json'))

timeline = []

for m in messages:
    timeline.append({
        "type": "message",
        "timestamp": m["timestamp"],
        "content": m["content"]
    })

for i in issues:
    timeline.append({
        "type": "ticket_created",
        "timestamp": i["created_at"],
        "id": i["id"],
        "title": i["title"],
        "description": i.get("description", "")
    })

timeline.sort(key=lambda x: x["timestamp"])
json.dump(timeline, open('timeline.json', 'w'), indent=2)
```

## Cost Estimate

For ~300 events (~14K tokens):
- Single call with Sonnet: ~$0.05
- Iterative (30 chunks) with Haiku: ~$0.10
- Iterative with Sonnet: ~$0.50
