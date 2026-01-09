"""Test runner for evaluating model performance on poker equity task."""
import json
import time
from typing import List, Dict
from grader import get_prompt, grade
from poker_utils import generate_random_scenario


def run_single_test(model_function, scenario: dict = None, verbose: bool = False) -> Dict:
    """Run a single test case.
    
    Args:
        model_function: Function that takes a prompt and returns a response
        scenario: Optional scenario to use (if None, generates random)
        verbose: Whether to print detailed info
    
    Returns:
        dict with test results
    """
    prompt, scenario = get_prompt(scenario)
    
    if verbose:
        print(f"\nPrompt:\n{prompt}\n")
    
    start_time = time.time()
    response = model_function(prompt)
    elapsed = time.time() - start_time
    
    if verbose:
        print(f"Response: {response}")
    
    passed, metadata = grade(response, scenario)
    
    result = {
        "passed": passed,
        "response": response,
        "elapsed_time": elapsed,
        **metadata
    }
    
    if verbose:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - Error: {metadata.get('error', 'N/A')}")
    
    return result


def run_multiple_tests(model_function, num_tests: int = 10, verbose: bool = False) -> Dict:
    """Run multiple test cases and aggregate results.
    
    Args:
        model_function: Function that takes a prompt and returns a response
        num_tests: Number of tests to run
        verbose: Whether to print detailed info for each test
    
    Returns:
        dict with aggregated results
    """
    results = []
    
    print(f"Running {num_tests} tests...")
    
    for i in range(num_tests):
        if not verbose:
            print(f"Test {i+1}/{num_tests}...", end=" ", flush=True)
        else:
            print(f"\n{'='*60}")
            print(f"Test {i+1}/{num_tests}")
            print('='*60)
        
        result = run_single_test(model_function, verbose=verbose)
        results.append(result)
        
        if not verbose:
            status = "✓" if result["passed"] else "✗"
            print(f"{status} (error: {result.get('error', 'N/A')})")
    
    # Calculate statistics
    num_passed = sum(1 for r in results if r["passed"])
    pass_rate = (num_passed / num_tests) * 100
    
    errors = [r["error"] for r in results if "error" in r and isinstance(r["error"], (int, float))]
    avg_error = sum(errors) / len(errors) if errors else None
    
    avg_time = sum(r["elapsed_time"] for r in results) / num_tests
    
    summary = {
        "num_tests": num_tests,
        "num_passed": num_passed,
        "pass_rate": pass_rate,
        "avg_error": avg_error,
        "avg_time": avg_time,
        "results": results
    }
    
    return summary


def print_summary(summary: Dict):
    """Print a summary of test results."""
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total tests:     {summary['num_tests']}")
    print(f"Passed:          {summary['num_passed']}")
    print(f"Pass rate:       {summary['pass_rate']:.1f}%")
    if summary['avg_error'] is not None:
        print(f"Avg error:       {summary['avg_error']:.1f} percentage points")
    print(f"Avg time:        {summary['avg_time']:.2f}s")
    print("="*60)


# Example model function (replace with actual API call)
def example_model(prompt: str) -> str:
    """Example model function - replace with actual model API call."""
    import random
    # This is a placeholder that returns random equity
    return str(random.randint(0, 100))


if __name__ == "__main__":
    # Example usage
    print("Testing with example (random) model...")
    summary = run_multiple_tests(example_model, num_tests=10, verbose=False)
    print_summary(summary)
    
    # Save results
    with open("test_results.json", "w") as f:
        # Remove response text to keep file size manageable
        clean_summary = {
            "num_tests": summary["num_tests"],
            "num_passed": summary["num_passed"],
            "pass_rate": summary["pass_rate"],
            "avg_error": summary["avg_error"],
            "avg_time": summary["avg_time"]
        }
        json.dump(clean_summary, f, indent=2)
    
    print("\nResults saved to test_results.json")
