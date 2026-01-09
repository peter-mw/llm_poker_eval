"""Example integration with Claude Haiku 4.5 API."""
import os
from anthropic import Anthropic
from test_runner import run_multiple_tests, print_summary


def claude_haiku_model(prompt: str) -> str:
    """Call Claude Haiku 4.5 via Anthropic API.
    
    Requires ANTHROPIC_API_KEY environment variable to be set.
    """
    client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    
    message = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=100,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return message.content[0].text


if __name__ == "__main__":
    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY environment variable not set")
        print("Set it with: $env:ANTHROPIC_API_KEY = 'your-api-key'")
        exit(1)
    
    print("Testing Claude Haiku 4.5 on poker equity evaluation...")
    print("This may take a few minutes...\n")
    
    # Run tests
    summary = run_multiple_tests(claude_haiku_model, num_tests=20, verbose=False)
    
    # Print results
    print_summary(summary)
    
    # Save detailed results
    import json
    with open("claude_haiku_results.json", "w") as f:
        # Save without full response text to keep manageable
        clean_results = []
        for r in summary["results"]:
            clean_results.append({
                "passed": r["passed"],
                "llm_equity": r.get("llm_equity"),
                "correct_equity": r.get("correct_equity"),
                "error": r.get("error"),
                "elapsed_time": r["elapsed_time"]
            })
        
        output = {
            "model": "claude-haiku-4-5",
            "num_tests": summary["num_tests"],
            "num_passed": summary["num_passed"],
            "pass_rate": summary["pass_rate"],
            "avg_error": summary["avg_error"],
            "avg_time": summary["avg_time"],
            "results": clean_results
        }
        json.dump(output, f, indent=2)
    
    print("\nDetailed results saved to claude_haiku_results.json")
