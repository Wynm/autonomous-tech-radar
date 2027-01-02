#!/usr/bin/env python3
"""
Tools-in-a-Loop Agent Engine MVP
Pure Python standard library implementation of an autonomous tool-using agent loop.
"""

import argparse
import ast
import json
import operator
import re
import sys
import urllib.request
from typing import Any, Dict, List


class ToolRegistry:
    """Manages available tools that the agent loop can invoke dynamically."""

    def __init__(self):
        self._tools = {}

    def register(self, name: str, description: str):
        def decorator(func):
            self._tools[name] = {"func": func, "description": description}
            return func

        return decorator

    def execute(self, name: str, **kwargs) -> Dict[str, Any]:
        if name not in self._tools:
            return {"success": False, "error": f"Tool '{name}' not found."}
        try:
            result = self._tools[name]["func"](**kwargs)
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def list_tools(self) -> Dict[str, str]:
        return {k: v["description"] for k, v in self._tools.items()}


# Initialize global registry
registry = ToolRegistry()


@registry.register("calculator", "Evaluates basic mathematical expressions safely.")
def safe_calculator(expression: str) -> float:
    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }

    def eval_expr(node):
        if isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.Constant) and isinstance(
            node.value, (int, float)
        ):
            return node.value
        elif isinstance(node, ast.BinOp):
            left = eval_expr(node.left)
            right = eval_expr(node.right)
            return allowed_operators[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = eval_expr(node.operand)
            if isinstance(node.op, ast.USub):
                return -operand
            elif isinstance(node.op, ast.UAdd):
                return operand
        raise ValueError(f"Unsupported node: {node}")

    tree = ast.parse(expression, mode="eval")
    return float(eval_expr(tree.body))


@registry.register(
    "text_analyzer", "Analyzes input text for word frequency and metrics."
)
def text_analyzer(text: str) -> Dict[str, Any]:
    words = re.findall(r"\w+", text.lower())
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return {
        "word_count": len(words),
        "unique_words": len(freq),
        "top_keywords": dict(sorted_freq[:5]),
    }


@registry.register(
    "json_extractor", "Parses a JSON string and extracts a target key."
)
def json_extractor(json_str: str, target_key: str) -> Any:
    data = json.loads(json_str)
    if isinstance(data, dict):
        return data.get(target_key, "Key not found")
    return "Invalid JSON object"


class AgentLoopEngine:
    """Core engine implementing the Tools-in-a-Loop execution cycle."""

    def __init__(self, tool_registry: ToolRegistry):
        self.registry = tool_registry

    def run_loop(
        self, execution_plan: List[Dict[str, Any]], max_iterations: int = 10
    ) -> List[Dict[str, Any]]:
        history = []

        print("[*] Initializing Tools-in-a-Loop Engine...")
        for iteration, step in enumerate(execution_plan[:max_iterations], 1):
            tool_name = step.get("tool")
            args = step.get("args", {})

            print(f"\n[Loop Step {iteration}] Calling Tool: '{tool_name}'")
            print(f" -> Arguments: {json.dumps(args)}")

            output = self.registry.execute(tool_name, **args)

            record = {
                "iteration": iteration,
                "tool": tool_name,
                "input": args,
                "output": output,
            }
            history.append(record)

            if output["success"]:
                print(f" -> Success: {output['result']}")
            else:
                print(f" -> Failed: {output['error']}")
                break

        print("\n[*] Execution Loop Finished.")
        return history


def run_self_test():
    """Self-test mechanism verifying core functionality without side effects."""
    print("=== STARTING SELF-TEST SUITE ===")
    test_reg = ToolRegistry()

    @test_reg.register("mock_tool", "Mock tool for unit test")
    def mock_tool(val: int) -> int:
        return val * 2

    engine = AgentLoopEngine(test_reg)
    test_plan = [{"tool": "mock_tool", "args": {"val": 21}}]
    history = engine.run_loop(test_plan)

    assert len(history) == 1, "Self-test failed: Loop iteration mismatch."
    assert history[0]["output"]["success"] is True, (
        "Self-test failed: Tool execution error."
    )
    assert history[0]["output"]["result"] == 42, (
        "Self-test failed: Result calculation incorrect."
    )

    # Built-in tools test
    calc_res = safe_calculator("(5 + 5) * 3")
    assert calc_res == 30.0, f"Calculator failed: expected 30.0, got {calc_res}"

    analyzer_res = text_analyzer("agent tools agent loop")
    assert analyzer_res["word_count"] == 4
    assert analyzer_res["top_keywords"]["agent"] == 2

    print("\n=== SELF-TEST RESULT: ALL TESTS PASSED (100% OK) ===")
    sys.exit(0)


def main():
    parser = argparse.ArgumentParser(
        description="Tools-in-a-Loop Autonomous Agent Execution Engine"
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run internal verification test suite",
    )
    parser.add_argument(
        "--plan",
        type=str,
        help="JSON string defining execution steps for tools loop",
    )

    args = parser.parse_args()

    if args.self_test:
        run_self_test()

    engine = AgentLoopEngine(registry)

    if args.plan:
        try:
            plan = json.loads(args.plan)
            results = engine.run_loop(plan)
            print("\nFinal Results Payload:")
            print(json.dumps(results, indent=2))
        except Exception as e:
            print(f"[-] Failed to execute plan: {e}")
            sys.exit(1)
    else:
        print("No dynamic plan provided. Running demonstration loop...\n")
        demo_plan = [
            {
                "tool": "calculator",
                "args": {"expression": "1500 * 0.20 + 450"},
            },
            {
                "tool": "text_analyzer",
                "args": {
                    "text": "Tools in a loop will define AI agents in 2026. Tools in a loop create value."
                },
            },
            {
                "tool": "json_extractor",
                "args": {
                    "json_str": '{"status": "success", "agent_id": "agent-99"}',
                    "target_key": "agent_id",
                },
            },
        ]
        results = engine.run_loop(demo_plan)
        print("\nDemonstration Results Payload:")
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
