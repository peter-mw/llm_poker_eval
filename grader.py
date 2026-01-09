"""Grader for LLM poker evaluation task."""
import re
from poker_utils import generate_random_scenario, calculate_range_equity, format_scenario


def grade(submission: str, scenario: dict = None) -> tuple[bool, dict]:
    """Grade the LLM's equity calculation.
    
    Args:
        submission: The LLM's response (should be a number 0-100)
        scenario: The poker scenario dict (if None, generates a new one)
    
    Returns:
        tuple of (passed: bool, metadata: dict)
    """
    # Generate scenario if not provided
    if scenario is None:
        scenario = generate_random_scenario()
    
    # Extract the scenario for metadata
    scenario_str = format_scenario(scenario)
    
    # Calculate the correct equity
    correct_equity = calculate_range_equity(
        scenario["hero_cards"],
        scenario["board"],
        scenario["opponent_range_desc"],
        num_simulations=2000  # More simulations for accuracy
    )
    
    # Parse the submission
    submission = submission.strip()
    
    # Try to extract a number from the submission
    match = re.search(r'\b(\d+(?:\.\d+)?)\b', submission)
    
    if not match:
        return False, {
            "error": "Could not find a number in the submission",
            "submission": submission,
            "scenario": scenario_str,
            "correct_equity": round(correct_equity, 1)
        }
    
    try:
        llm_equity = float(match.group(1))
    except ValueError:
        return False, {
            "error": "Could not parse equity value",
            "submission": submission,
            "scenario": scenario_str,
            "correct_equity": round(correct_equity, 1)
        }
    
    # Check if equity is in valid range
    if llm_equity < 0 or llm_equity > 100:
        return False, {
            "error": f"Equity {llm_equity} is out of range [0, 100]",
            "submission": submission,
            "scenario": scenario_str,
            "correct_equity": round(correct_equity, 1)
        }
    
    # Calculate error
    error = abs(llm_equity - correct_equity)
    
    # Pass if within 15 percentage points (allows for Monte Carlo variance)
    # This tolerance accounts for:
    # 1. Monte Carlo simulation variance
    # 2. LLM's approximate reasoning about hand strength
    # 3. Complexity of equity calculations
    tolerance = 15.0
    passed = error <= tolerance
    
    metadata = {
        "llm_equity": llm_equity,
        "correct_equity": round(correct_equity, 1),
        "error": round(error, 1),
        "scenario": scenario_str,
        "submission": submission,
        "tolerance": tolerance
    }
    
    return passed, metadata


def get_prompt(scenario: dict = None) -> tuple[str, dict]:
    """Get the full prompt for the task.
    
    Returns:
        tuple of (prompt: str, scenario: dict)
    """
    if scenario is None:
        scenario = generate_random_scenario()
    
    with open("prompt.txt", "r") as f:
        base_prompt = f.read()
    
    scenario_str = format_scenario(scenario)
    
    full_prompt = f"{base_prompt}\n\n{scenario_str}"
    
    return full_prompt, scenario


if __name__ == "__main__":
    # Test the grader
    prompt, scenario = get_prompt()
    print("Prompt:")
    print(prompt)
    print("\n" + "="*50 + "\n")
    
    # Calculate correct answer
    correct_equity = calculate_range_equity(
        scenario["hero_cards"],
        scenario["board"],
        scenario["opponent_range_desc"],
        num_simulations=2000
    )
    print(f"Correct equity: {correct_equity:.1f}%")
    
    # Test some submissions
    test_submissions = [
        str(int(correct_equity)),  # Correct
        str(int(correct_equity + 10)),  # Within tolerance
        str(int(correct_equity + 20)),  # Outside tolerance
        "The equity is approximately 50%",  # With text
        "garbage",  # Invalid
    ]
    
    print("\nTesting submissions:")
    for sub in test_submissions:
        passed, metadata = grade(sub, scenario)
        print(f"  '{sub}' -> {'PASS' if passed else 'FAIL'} (error: {metadata.get('error', metadata.get('error', 'N/A'))})")
