no flaky tests

test commands:
python run_tests.py (for gherkin tests)
pytest (for automated test suite covering unit, integration, smoke, architecture and contract tests)

expected outcome: 
[...], 0 failed, 0 skipped
X passed, X warnings, no errors
(until now at least 1 warning due to us not using httpx2)


linter:
python -m pylint app tests run_tests.py --fail-under=9
expected outcome: minimum 9/10 scoring
