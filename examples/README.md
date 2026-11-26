# Runnable demonstration

`sample-operations.csv` is **synthetic**, not a real marketplace or company export. It models two complete months (September and October 2026), two sites and two categories to test the analysis workflow.

Run from the skill directory:

```bash
python3 scripts/analyze.py --input examples/sample-operations.csv --output examples/case-report.html --title '保温杯经营诊断（模拟案例）' --evidence-status simulated --source-note '合成经营样例 examples/sample-operations.csv；覆盖2026-09和2026-10两个完整月份；8条SKU月记录；所有数值均为演示。'
```

For real data, first map the export to `references/data-contract.md`. Set `--evidence-status observed` and provide a precise `--source-note` with source file, effective dates, scope, and exclusions. Review metric definitions before relying on the results.
