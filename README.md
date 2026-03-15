# claude-tools-pack

A comprehensive pack of pre-built tools for Claude `tool_use` -- ready to plug into any Claude agent.

## Support This Project

If you find this useful, consider donating:

**BTC:** `bc1pzwa89e05x3ym25729tdduc0t77ktpe2xf24mwlw6ryamx3dz6v9q478eul`

**SOL:** `DScse4Skd1JpW3sc7RrdMeJdZVkUpXw6X98B28Uv9Gmp`

---

## Features

- **Calculator Tools** -- Calculator, UnitConverter, DateCalculator
- **Web Tools** -- WebFetch, WebSearch (via DuckDuckGo)
- **File Tools** -- FileRead, FileWrite, FileList
- **Text Tools** -- WordCount, Summarize, Translate
- **Data Tools** -- JSONParser, CSVReader, SQLiteQuery
- **System Tools** -- RunCommand, GetEnvVar, SystemInfo

All tools generate Claude-compatible `tool_use` schemas automatically from Python functions.

## Quick Start

```python
from claude_tools_pack import ToolRegistry

registry = ToolRegistry()
registry.register_all()

# Get schemas formatted for Claude API
schemas = registry.get_schemas_for_claude()

# Execute a tool call from Claude's response
result = registry.execute_tool_call("calculator", {"expression": "2 + 2"})
```

## Installation

```bash
pip install -r requirements.txt
```

See [INSTALL.md](INSTALL.md) for detailed setup instructions.

## Usage with Claude API

```python
import anthropic
from claude_tools_pack import ToolRegistry, format_tool_result

client = anthropic.Anthropic()
registry = ToolRegistry()
registry.register_all()

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    tools=registry.get_schemas_for_claude(),
    messages=[{"role": "user", "content": "What is 42 * 17?"}],
)

for block in response.content:
    if block.type == "tool_use":
        result = registry.execute_tool_call(block.name, block.input)
        print(format_tool_result(block.id, result))
```

## Project Structure

```
claude_tools_pack/
    __init__.py          # Package exports
    schema.py            # ToolSchema: generate Claude tool_use format
    base.py              # BaseTool abstract base class
    formatter.py         # Format tool results for Claude API
    registry.py          # ToolRegistry: register, list, execute tools
    tools/
        __init__.py
        calculator.py    # Calculator, UnitConverter, DateCalculator
        web.py           # WebFetch, WebSearch
        file.py          # FileRead, FileWrite, FileList
        text.py          # WordCount, Summarize, Translate
        data.py          # JSONParser, CSVReader, SQLiteQuery
        system.py        # RunCommand, GetEnvVar, SystemInfo
examples/
    basic_tools.py
    claude_integration.py
```

## License

MIT License. See [LICENSE](LICENSE).
