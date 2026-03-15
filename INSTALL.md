# Installation Guide

## Prerequisites

- Python 3.10 or higher
- pip

## Setup

1. Clone the repository:

```bash
git clone https://github.com/DarnOsint/claude-tools-pack.git
cd claude-tools-pack
```

2. (Recommended) Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Verify the installation:

```python
from claude_tools_pack import ToolRegistry

registry = ToolRegistry()
registry.register_all()
print(f"Loaded {len(registry.tools)} tools")
```

## Optional Dependencies

- **anthropic** -- Required only if you want to use the Claude API integration example.

```bash
pip install anthropic
```

## Usage

See [README.md](README.md) for usage examples and the `examples/` directory for complete scripts.
