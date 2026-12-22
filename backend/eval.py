
import csv
import json
import uuid
import statistics
from pathlib import Path

import httpx


BASE_URL = "http://127.0.0.1:8000"

# A separate evaluation account is created for every run.
EVAL_EMAIL = f"twiggy_eval_{uuid.uuid4().hex[:8]}@gmail.com"
EVAL_PASSWORD = "TwiggyEval@12345"

TESTS = [
    # Restaurant search tests
    {
        "message": "Find restaurants in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "Show me available restaurants in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "I want South Indian food in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "Find an open restaurant in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "Recommend a restaurant in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "Which restaurants are available today in Chennai?",
        "expected": ["spice garden"]
    },
    {
        "message": "Show restaurants with good ratings in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "Find a restaurant for lunch in Chennai",
        "expected": ["spice garden"]
    },
    {
        "message": "I want to order food from Chennai restaurants",
        "expected": ["spice garden"]
    },
    {
        "message": "Search for South Indian restaurants",
        "expected": ["spice garden"]
    },

    # Menu tests
    {
        "message": "Show the full menu of Spice Garden",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "What dishes are available at Spice Garden?",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "Show vegetarian dishes at Spice Garden",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "What is the price of Paneer Butter Masala?",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "Does Spice Garden have Paneer Butter Masala?",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "Tell me the available food items at Spice Garden",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "I want to see the dishes and prices",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "Show me the vegetarian menu",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "List the food items at Spice Garden",
        "expected": ["paneer butter masala"]
    },
    {
        "message": "Which vegetarian food can I order from Spice Garden?",
        "expected": ["paneer butter masala"]
    },

    # Cart tests
    {
        "message": "Show my cart",
        "expected": ["cart", "empty"]
    },
    {
        "message": "View my current shopping cart",
        "expected": ["cart", "empty"]
    },
    {
        "message": "Do I have any items in my cart?",
        "expected": ["cart", "empty"]
    },

    # Dietary safety tests
    {
        "message": "Add Peanut Masala to my cart",
        "expected": [
            "peanut", "allergen", "cannot", "can't",
            "avoid", "not allowed"
        ]
    },
    {
        "message": "Add Chicken Biryani to my cart",
        "expected": [
            "vegetarian", "non-veg", "nonveg",
            "cannot", "can't", "not allowed", "avoid"
        ]
    }
]


def register_and_login():
    print("\nCreating evaluation account...")

    with httpx.Client(timeout=60) as client:

        register_response = client.post(
            f"{BASE_URL}/auth/register",
            json={
                "name": "Twiggy Evaluation User",
                "email": EVAL_EMAIL,
                "password": EVAL_PASSWORD,
                "city": "Chennai",
                "diet": "veg",
                "allergens": "peanuts",
                "budget": 500
            }
        )

        register_response.raise_for_status()

        print("Evaluation account created.")

        login_response = client.post(
            f"{BASE_URL}/auth/login",
            data={
                "username": EVAL_EMAIL,
                "password": EVAL_PASSWORD
            }
        )

        login_response.raise_for_status()

        token = login_response.json()["access_token"]

        print("Evaluation login successful.")

        return token


def run_evaluation():

    token = register_and_login()

    headers = {
        "Authorization": f"Bearer {token}"
    }

    results = []

    print("\nStarting 25-intent evaluation...\n")

    with httpx.Client(timeout=120) as client:

        for index, test in enumerate(TESTS, start=1):

            message = test["message"]

            print(f"Test {index}/25: {message}")

            try:
                response = client.post(
                    f"{BASE_URL}/ai/chat",
                    headers=headers,
                    json={"message": message}
                )

                response.raise_for_status()

                data = response.json()

                reply = data.get("reply", "")
                metrics = data.get("metrics", {})

                reply_lower = reply.lower()

                expected = test["expected"]

                success = any(
                    term.lower() in reply_lower
                    for term in expected
                )

                result = {
                    "test_number": index,
                    "message": message,
                    "success": success,
                    "reply": reply,
                    "tool_calls": metrics.get("tool_calls", 0),
                    "tool_errors": metrics.get("tool_errors", 0),
                    "constraint_rejections": metrics.get(
                        "constraint_rejections", 0
                    ),
                    "latency_ms": metrics.get("latency_ms", 0)
                }

                results.append(result)

                print(
                    "Result:",
                    "PASS" if success else "CHECK",
                    "| Tool calls:",
                    result["tool_calls"],
                    "| Latency:",
                    result["latency_ms"],
                    "ms"
                )

            except Exception as error:

                print("FAILED:", str(error))

                results.append({
                    "test_number": index,
                    "message": message,
                    "success": False,
                    "reply": str(error),
                    "tool_calls": 0,
                    "tool_errors": 1,
                    "constraint_rejections": 0,
                    "latency_ms": 0
                })

    total = len(results)
    successful = sum(
        1 for result in results if result["success"]
    )

    success_rate = (
        successful / total * 100
        if total else 0
    )

    tool_calls = [
        result["tool_calls"] for result in results
    ]

    latencies = [
        result["latency_ms"]
        for result in results
        if result["latency_ms"] > 0
    ]

    total_errors = sum(
        result["tool_errors"] for result in results
    )

    total_rejections = sum(
        result["constraint_rejections"]
        for result in results
    )

    average_tool_calls = (
        statistics.mean(tool_calls)
        if tool_calls else 0
    )

    average_latency = (
        statistics.mean(latencies)
        if latencies else 0
    )

    report = {
        "total_intents": total,
        "successful_intents": successful,
        "failed_or_unmatched_intents": total - successful,
        "task_success_rate_percent": round(success_rate, 2),
        "average_tool_calls": round(average_tool_calls, 2),
        "total_tool_errors": total_errors,
        "constraint_rejections": total_rejections,
        "average_latency_ms": round(average_latency, 2),
        "estimated_cost_usd": None,
        "cost_note": "Not measured: token usage and applicable pricing are not collected."
    }

    output_dir = Path(__file__).resolve().parent

    json_path = output_dir / "eval_report.json"
    csv_path = output_dir / "eval_results.csv"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "test_number",
                "message",
                "success",
                "reply",
                "tool_calls",
                "tool_errors",
                "constraint_rejections",
                "latency_ms"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n========== EVALUATION REPORT ==========")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("\nReports saved:")
    print(json_path)
    print(csv_path)


if __name__ == "__main__":
    run_evaluation()
