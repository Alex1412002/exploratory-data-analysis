import sys
import pytest


def run_all_tests():
    """
    Launch all tests.
    """
    return pytest.main(["-v", "backend/tests/"])


def run_specific_module(module_name):
    """
    Launch specific tests.
    """
    return pytest.main(["-v", f"backend/tests/test_{module_name}.py"])


def main():
    if len(sys.argv) > 1:
        option = sys.argv[1].lower()
    else:
        option = "all"

    commands = {
        "all": run_all_tests,
        "preprocessing_endpoints": lambda: run_specific_module(
            "preprocessing_endpoints"
        ),
        "preprocessing_api": lambda: run_specific_module("preprocessing_api"),
        "loader": lambda: run_specific_module("loader"),
        "transformer": lambda: run_specific_module("transformer"),
        "apriori": lambda: run_specific_module("apriori"),
        "prefixspan": lambda: run_specific_module("prefixspan"),
        "fpgrowth": lambda: run_specific_module("fpgrowth"),
        "spade": lambda: run_specific_module("spade"),
        "unified": lambda: run_specific_module("unified"),
        "metrics": lambda: run_specific_module("metrics"),
        "scoring": lambda: run_specific_module("scoring"),
        "sampler": lambda: run_specific_module("sampler"),
        "feedback": lambda: run_specific_module("feedback"),
    }

    if option in commands:
        exit_code = commands[option]()

        sys.exit(exit_code)
    else:
        print(f"Unknown option: {option}")
        sys.exit(1)


if __name__ == "__main__":
    main()
