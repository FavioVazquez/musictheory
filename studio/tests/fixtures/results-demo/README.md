Copy of eval/results/render_example (synthetic eval fixture, not a result) for studio tests.
Some examples.csv rows are pointed at the studio's own run-demo fixture samples so example audio can render; the others keep the original (deleted) paths, to test 'file not found'.
The eval run's absolute temp-directory paths are rewritten as the relative placeholder e2e/ in report.json and report.md; tests/test_smoke.py checks that no fixture holds a temp or home directory path.
