"""Full Claude API integration example.

Requires:
    pip install anthropic

Set the ANTHROPIC_API_KEY environment variable before running.

Run:
    python examples/claude_integration.py
"""

import json

from claude_tools_pack import ToolRegistry, format_tool_result, format_tool_error

try:
    import anthropic
except ImportError:
    print("Install the anthropic package: pip install anthropic")
    raise SystemExit(1)


def run_agent(user_message: str, max_turns: int = 5) -> None:
    """Run a simple tool-use agent loop."""

    client = anthropic.Anthropic()
    registry = ToolRegistry()
    registry.register_all()

    tools = registry.get_schemas_for_claude()
    messages = [{"role": "user", "content": user_message}]

    print(f"User: {user_message}\n")

    for turn in range(max_turns):
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            tools=tools,
            messages=messages,
        )

        # Collect assistant content and any tool calls.
        assistant_content = response.content
        messages.append({"role": "assistant", "content": assistant_content})

        tool_calls = [block for block in assistant_content if block.type == "tool_use"]

        # Print any text the model produced.
        for block in assistant_content:
            if hasattr(block, "text"):
                print(f"Claude: {block.text}")

        if not tool_calls:
            # No more tool calls -- we are done.
            break

        # Execute each tool call and build tool_result messages.
        tool_results = []
        for tc in tool_calls:
            print(f"  [tool_use] {tc.name}({json.dumps(tc.input)})")
            try:
                result = registry.execute_tool_call(tc.name, tc.input)
                print(f"  [result]   {str(result)[:200]}")
                tool_results.append(format_tool_result(tc.id, result))
            except Exception as exc:
                print(f"  [error]    {exc}")
                tool_results.append(format_tool_error(tc.id, exc))

        messages.append({"role": "user", "content": tool_results})

    print("\n--- Done ---")


if __name__ == "__main__":
    run_agent("What is 42 multiplied by 17, and what is that number in hexadecimal?")
