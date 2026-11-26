# Runnable demonstration

`sample-operations.csv` is **synthetic**, not a real marketplace or company export. It models two complete months (September and October 2026), two sites and two categories to test the analysis workflow.

Run from the skill directory:

```bash
python3 scripts/analyze.py --input examples/sample-operations.csv --output examples/case-report.html --title 'Insulated Drinkware Operating Diagnosis (Synthetic Example)' --evidence-status simulated --source-note 'Synthetic records in examples/sample-operations.csv; September and October 2026; eight SKU-month rows; all values are for demonstration.'
```

For real data, first map the export to `references/data-contract.md`. Set `--evidence-status observed` and provide a precise `--source-note` with source file, effective dates, scope, and exclusions. Review metric definitions before relying on the results.

English is the default report language. Add `--lang zh` to generate an optional Chinese report, using a separate output path.
