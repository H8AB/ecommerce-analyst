# 本地网页/API 接入

运行 `python3 scripts/web_server.py` 后，浏览器访问 `http://127.0.0.1:8765`。表单仅在本地进程处理提交内容，服务器不持久化数据。关闭进程即可停止服务。

`POST http://127.0.0.1:8765/api/analyze` 接受 UTF-8 JSON：

```json
{
  "csv": "platform,site,currency,category,period,sku,visits,orders,units,gross_revenue,discounts,refunds,cogs,platform_fees,fulfillment,ad_spend,stockout_days\n...",
  "title": "经营诊断",
  "evidence_status": "observed",
  "source_note": "来源、有效数据日期、覆盖范围与缺口"
}
```

成功时返回 `text/html; charset=utf-8`，输入无效时返回 400 和简短错误页；请求正文上限为 2 MB。`evidence_status=observed` 只表示输入是用户提供的数据，不等于程序已核验来源真实性。

这是供 AI 网页应用调用的确定性计算接口。网页应用需自行给智能体提供 `SKILL.md` 指令、连接外部数据源，并处理身份验证、权限、限流与数据留存。不要把此无认证的参考服务直接暴露到公网。
