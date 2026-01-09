"""
Configuration file for the poker equity evaluation task.
Modify these values to adjust task difficulty and behavior.
"""

# Grading parameters
TOLERANCE = 15.0  # Acceptable error in percentage points (default: 15)
                  # Lower = harder (10 = ~10-20% pass rate)
                  # Higher = easier (20 = ~30-50% pass rate)

# Equity calculation parameters
NUM_SIMULATIONS = 2000  # Monte Carlo simulations for ground truth
                        # Higher = more accurate but slower
                        # 1000-2000 recommended

# Opponent range types (used in scenario generation)
RANGE_TYPES = [
    ("any two cards", "random"),
    ("pocket pair", "pair"),
    ("suited cards", "suited"),
    ("broadway cards (T or higher)", "broadway"),
    ("connected cards", "connected"),
]

# Test runner parameters
DEFAULT_NUM_TESTS = 20  # Number of tests to run by default
VERBOSE_OUTPUT = False  # Show detailed output for each test

# Model parameters (for Claude Haiku integration)
MODEL_NAME = "claude-haiku-4-5"
MAX_TOKENS = 100  # Max tokens for model response
TEMPERATURE = 1.0  # Temperature for model (1.0 = default)

# Display parameters
SHOW_FULL_PROMPT = False  # Show full prompt in examples
SHOW_SCENARIO_DETAILS = True  # Show card details in output


def get_config():
    """Return configuration as a dictionary."""
    return {
        "tolerance": TOLERANCE,
        "num_simulations": NUM_SIMULATIONS,
        "range_types": RANGE_TYPES,
        "default_num_tests": DEFAULT_NUM_TESTS,
        "verbose_output": VERBOSE_OUTPUT,
        "model_name": MODEL_NAME,
        "max_tokens": MAX_TOKENS,
        "temperature": TEMPERATURE,
        "show_full_prompt": SHOW_FULL_PROMPT,
        "show_scenario_details": SHOW_SCENARIO_DETAILS,
    }


def update_grader_tolerance(new_tolerance):
    """Helper to update tolerance in grader.py"""
    import os
    grader_path = os.path.join(os.path.dirname(__file__), "grader.py")
    
    with open(grader_path, 'r') as f:
        content = f.read()
    
    # Replace tolerance value
    import re
    pattern = r'tolerance = \d+\.?\d*'
    replacement = f'tolerance = {new_tolerance}'
    new_content = re.sub(pattern, replacement, content)
    
    with open(grader_path, 'w') as f:
        f.write(new_content)
    
    print(f"Updated grader.py tolerance to {new_tolerance}")


if __name__ == "__main__":
    # Display current configuration
    print("Current Configuration:")
    print("="*60)
    config = get_config()
    for key, value in config.items():
        if key != "range_types":
            print(f"{key:25}: {value}")
    print("="*60)
