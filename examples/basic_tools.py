"""Basic demonstration of claude-tools-pack.

Run:
    python examples/basic_tools.py
"""

from claude_tools_pack import ToolRegistry

def main() -> None:
    registry = ToolRegistry()
    registry.register_all()

    print(f"Registered {len(registry)} tools: {registry.list_tools()}\n")

    # Calculator
    print("--- Calculator ---")
    print(registry.execute_tool_call("calculator", {"expression": "sqrt(144) + 3**2"}))

    # Unit converter
    print("\n--- Unit Converter ---")
    print(registry.execute_tool_call("unit_converter", {
        "value": 100, "from_unit": "km", "to_unit": "mi"
    }))

    # Date calculator
    print("\n--- Date Calculator ---")
    print(registry.execute_tool_call("date_calculator", {
        "operation": "diff", "date1": "2025-01-01", "date2": "2025-12-31"
    }))

    # Word count
    print("\n--- Word Count ---")
    print(registry.execute_tool_call("word_count", {
        "text": "Hello world. This is a test sentence. Claude tools are great!"
    }))

    # Summarize
    print("\n--- Summarize ---")
    sample = (
        "Machine learning is a subset of artificial intelligence. "
        "It allows systems to learn from data. "
        "Deep learning is a subset of machine learning. "
        "Neural networks are inspired by the human brain. "
        "They have revolutionised many fields including computer vision and NLP."
    )
    print(registry.execute_tool_call("summarize", {"text": sample, "num_sentences": 2}))

    # JSON parser
    print("\n--- JSON Parser ---")
    data = '{"users": [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]}'
    print(registry.execute_tool_call("json_parser", {"json_string": data, "path": "users.0.name"}))

    # System info
    print("\n--- System Info ---")
    print(registry.execute_tool_call("system_info", {}))

    # Print Claude schemas
    print("\n--- Claude Schemas (first 2) ---")
    import json
    schemas = registry.get_schemas_for_claude()
    for s in schemas[:2]:
        print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
