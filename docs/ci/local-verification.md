no flaky tests

test commands:
python run_tests.py (for gherkin tests)
pytest (for automated test suite covering unit, integration, smoke, architecture and contract tests)


linter:
pylint app tests run_tests.py --fail-under=9
