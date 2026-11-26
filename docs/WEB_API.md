# Local browser and API guide

Run `python3 scripts/web_server.py` and open `http://127.0.0.1:8765`. The form is in English by default; `/?lang=zh` shows the optional Chinese form. All file content is processed by the local process and is not saved after it stops.

For an application backend, send JSON to `POST http://127.0.0.1:8765/api/analyze`:

```json
{
  "csv": "platform,site,currency,category,period,sku,visits,orders,units,gross_revenue,discounts,refunds,cogs,platform_fees,fulfillment,ad_spend,stockout_days\n...",
  "title": "Operating diagnosis",
  "evidence_status": "observed",
  "source_note": "Source file, effective dates, coverage, and exclusions",
  "lang": "en"
}
```

`lang` is optional; `en` is the default and `zh` generates Chinese. A valid request returns `text/html; charset=utf-8`. Invalid input returns HTTP 400. The request body limit is 2 MB. `observed` means the user supplied records; the program does not independently verify their authenticity.

This server binds to `127.0.0.1` and has no user accounts, cloud upload, or model integration. Add authentication, authorization, rate limits, retention rules, and model integration before any public deployment. The Agent Skill in `SKILL.md` supplies the analysis workflow.

[中文接口指南](WEB_API_CN.md)
