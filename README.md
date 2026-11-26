# Ecommerce Analyst

Turn marketplace, site, category, and internal operating records into a traceable business decision. The default deliverable is a standalone HTML report. The Agent Skill guides the analysis; a dependency-free Python 3.9+ program validates a normalized CSV, calculates metrics, and renders the report.

**Language:** English is the default for the repository, local web form, and generated reports. [简体中文说明](README.zh-CN.md) and a Chinese report option are available.

> **Synthetic example.** The Amazon US and Shopee MY records in this repository are invented for demonstration. They do not describe real marketplace demand or company performance. [Open the reports in a browser](https://h8ab.github.io/ecommerce-analyst/) · [English HTML report](https://h8ab.github.io/ecommerce-analyst/examples/case-report.html) · [Chinese HTML report](https://h8ab.github.io/ecommerce-analyst/examples/case-report.zh-CN.html) · [Case study](docs/CASE_STUDY.md).

## Questions it can answer

- When site contribution falls, should the team inspect revenue, ads, refunds, or fulfillment first?
- Which categories lag while their site grows?
- How can cross-site comparisons preserve currency, category definitions, and evidence limits?
- Which owner, test, success measure, and stop condition belong to each recommendation?

The workflow is in [SKILL.md](SKILL.md). [Data contract](references/data-contract.md), [decision framework](references/decision-framework.md), and [report specification](references/report-spec.md) define the calculations and reasoning. Public marketplace data depends on sources available to the host agent; this repository does **not** include an Amazon or Shopee scraper. The bundled program processes a normalized operating CSV.

## Run the example

From the repository root:

```bash
python3 scripts/analyze.py \
  --input examples/sample-operations.csv \
  --output examples/case-report.html \
  --title 'Insulated Drinkware Operating Diagnosis (Synthetic Example)' \
  --evidence-status simulated \
  --source-note 'Synthetic records in examples/sample-operations.csv; September and October 2026; eight SKU-month rows; all values are for demonstration.'
```

The [hosted example](https://h8ab.github.io/ecommerce-analyst/examples/case-report.html) opens directly in a browser. The generated file also works offline. For a Chinese report, add `--lang zh`, choose a Chinese title and source note, and write to a separate HTML file.

## Analyze your own data

1. Map your exports to the header in `examples/sample-operations.csv`. One row represents a platform, site, category, month, and SKU.
2. Check whether revenue already reflects discounts and refunds, whether ad spend belongs to the same SKU and month, and whether currency and category mappings are comparable.
3. Replace the input, title, and source note in the command. Set `--evidence-status observed`. State source files, effective dates, coverage, and gaps in `--source-note`.
4. Read the report's definitions and source limits before treating its recommended actions as tests for your business.

The program compares exactly two `YYYY-MM` periods and requires every site in both. It does not calculate tax, fixed overhead, ad-attributed revenue, total market size, or exact ROAS. It never totals different currencies. Missing required fields must be supplied or the analysis scoped down; do not fabricate them.

## Install in an AI agent

- **Codex:** Copy this repository folder to `~/.codex/skills/ecommerce-analyst/` or a project skill directory, with `SKILL.md` at the root.
- **Claude Code:** Copy it to `.claude/skills/ecommerce-analyst/`. For **Claude on the web**, import the Claude ZIP if your account supports custom skills.
- **WorkBuddy:** Import the WorkBuddy ZIP from the release assets.

Build the two ZIPs locally with `python3 scripts/package_skill.py`. They are written to `dist/`. Host installation flows can change; check the current [Codex](https://developers.openai.com/plugins/concepts/skills), [Claude](https://code.claude.com/docs/en/skills), and [WorkBuddy](https://open.workbuddy.cn/docs/skill) documentation.

## Browser and API

Run `python3 scripts/web_server.py`, then open `http://127.0.0.1:8765`. The form defaults to English and links to an optional Chinese version. An AI application backend can send JSON to local `POST /api/analyze` with `csv`, `title`, `evidence_status`, `source_note`, and optional `lang` (`en` by default, `zh` for Chinese). The response is HTML. See [API guide](docs/WEB_API.md).

The server binds only to localhost, stores no submissions, and contains no model call. A public deployment needs authentication, access control, rate limiting, retention rules, and model integration. Provide `SKILL.md` to the agent as its analysis instructions.

## Development and license

Run `python3 -m unittest discover -s tests -v`. The code is under the [MIT license](LICENSE). See [CONTRIBUTING.md](CONTRIBUTING.md). Do not commit private business records, credentials, or copyrighted marketplace snapshots.
