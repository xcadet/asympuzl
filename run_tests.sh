#!/bin/bash
# Test runner script for asympuz

set -e  # Exit on any error

echo "=== Asympuz Test Suite ==="
echo

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "Error: pytest not found. Please install pytest:"
    echo "  pip install pytest pytest-cov"
    exit 1
fi

# Set PYTHONPATH to include current directory
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Default action
ACTION=${1:-"all"}

case $ACTION in
    "all")
        echo "Running all tests..."
        python -m pytest tests/ -v
        ;;
    "unit")
        echo "Running unit tests..."
        python -m pytest tests/ -m "not slow and not integration" -v
        ;;
    "integration")
        echo "Running integration tests..."
        python -m pytest tests/ -m "integration" -v
        ;;
    "evaluation")
        echo "Running evaluation tests..."
        python -m pytest tests/evaluation/ -v
        ;;
    "core")
        echo "Running core module tests..."
        python -m pytest tests/test_puzzle.py tests/test_actions.py tests/test_environment.py tests/test_utils.py -v
        ;;
    "fast")
        echo "Running fast tests (excluding slow tests)..."
        python -m pytest tests/ -m "not slow" -v
        ;;
    "coverage")
        echo "Running tests with coverage report..."
        python -m pytest tests/ --cov=. --cov-report=html --cov-report=term -v
        echo
        echo "Coverage report generated in htmlcov/"
        ;;
    "help"|"-h"|"--help")
        echo "Usage: $0 [ACTION]"
        echo
        echo "Actions:"
        echo "  all         Run all tests (default)"
        echo "  unit        Run unit tests only"
        echo "  integration Run integration tests only"
        echo "  evaluation  Run evaluation module tests"
        echo "  core        Run core module tests (puzzle, actions, environment, utils)"
        echo "  fast        Run fast tests (exclude slow tests)"
        echo "  coverage    Run tests with coverage report"
        echo "  help        Show this help message"
        echo
        echo "Examples:"
        echo "  $0                # Run all tests"
        echo "  $0 core          # Run core module tests"
        echo "  $0 coverage      # Run with coverage"
        ;;
    *)
        echo "Error: Unknown action '$ACTION'"
        echo "Run '$0 help' for usage information"
        exit 1
        ;;
esac

echo
echo "=== Test run completed ==="
