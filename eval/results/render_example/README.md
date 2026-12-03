# Rendering example (synthetic fixture, not a result)

Output of `tests/test_pipeline.py` (60 fixture pieces, a bar-shuffled "model", tiny baselines), rendered by
`eval render`. It shows the layout of `report.md` and the columns of `tables/*.csv` that the studio lane's figures can
read. The numbers mean nothing; the report itself says "NOT a pre-registered analysis". Paths point to a deleted
temporary directory, printed as `<tmp>/...` (`eval render` writes no absolute temp, repository or home path;
report.json here was rewritten the same way).

The fixture also gives arm A a real-music pool (`heldout_pool`), which section 8 does not allow, so the status line
lists that as a reason too: this is the guard working, not a fault in a real run.
