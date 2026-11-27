# 电商生意看明白 · Ecommerce Analyst

## 先这样用

直接说你要做的决定，比如“下个月重点做哪个品类”或“这个新品值得上吗”。告诉我平台、站点和时间范围；有订单、成本或竞品资料时发来即可。

我会先说明结论、依据和仍需验证的地方，再给图表报告。你可以要求“只比较这两个站点”“把建议变成下周的测试计划”。

不需要自己整理字段或写 JSON。没有的数据会明确标注，不会把公开商品列表当成整个市场。公开演示只用合成或已公开资料。

[English README](README.md) · 中文说明为可选版本。命令行报告默认英文；生成中文报告请加 `--lang zh`。

把电商平台、站点、品类与企业经营记录转成可追溯的决策分析，默认输出独立 HTML。技能负责分析流程；随附的 Python 程序负责校验 CSV、计算指标和生成报告。使用 Python 3.9+，无需第三方运行依赖。

> **案例是模拟数据。** 仓库中的 Amazon 美国站和 Shopee 马来西亚站记录均为合成样例，不代表真实平台或企业业绩。[直接打开中文 HTML 报告](https://h8ab.github.io/ecommerce-analyst/examples/case-report.zh-CN.html) · [阅读完整案例](docs/CASE_STUDY_CN.md)

## 能解决什么问题

- 某站点贡献下降，应该先核查收入、投放、退款还是履约？
- 一个站点增长时，哪些品类未同步增长？
- 跨站点比较时，如何保留币种、品类口径和证据范围？
- 如何把结论转成负责人、验证动作与成功指标？

分析遵循 `SKILL.md`；字段与公式见 [数据契约](references/data-contract.md)，判断原则见 [分析框架](references/decision-framework.md)。公开平台数据的获取依赖宿主可用的数据源或连接器，本仓库**没有内置 Amazon/Shopee 抓取器**。随附计算程序目前处理统一格式的企业经营 CSV。

## 进阶：运行案例

在仓库目录执行：

```bash
python3 scripts/analyze.py \
  --input examples/sample-operations.csv \
  --output examples/case-report.html \
  --title '保温杯经营诊断（模拟案例）' \
  --evidence-status simulated \
  --source-note '合成经营样例 examples/sample-operations.csv；覆盖2026-09和2026-10两个完整月份；8条SKU月记录；所有数值均为演示。' \
  --lang zh
```

用浏览器打开 `examples/case-report.html`。输入 CSV 和报告都可离线使用。案例的计算过程、行动建议和限制见 [案例说明](docs/CASE_STUDY_CN.md)。

## 进阶：分析自己的数据

1. 复制 `examples/sample-operations.csv` 的表头，按 [字段定义](references/data-contract.md)映射你的导出文件。每行对应平台、站点、品类、月份、SKU。
2. 核对销售额是否已扣折扣和退款、广告费是否按相同 SKU 和月份归属、币种及类目映射是否一致。
3. 将命令中的输入、标题改为你的文件和问题，设置 `--evidence-status observed`；在 `--source-note` 写明来源文件、有效数据日期、覆盖范围和缺口。
4. 阅读报告的“口径与范围”“来源与限制”。把建议作为待验证假设，结合企业约束决定执行。

程序目前要求两个 `YYYY-MM` 月份，且每个平台站点在两个期间都有记录；不提供税费、固定开支、广告归因收入、全市场规模或精确 ROAS。不同币种的金额不会合计。缺少必填字段时，先补齐或调整分析任务，不要填造数值。

## 3. 安装到智能体

- **Codex**：将仓库文件夹放入 `~/.codex/skills/ecommerce-analyst/`，或放入项目的技能目录，确保根部有 `SKILL.md`。
- **Claude Code**：将文件夹放入 `.claude/skills/ecommerce-analyst/`；**claude.ai**：运行下方打包命令，上传 Claude ZIP（需账号支持自定义技能）。
- **WorkBuddy**：运行打包命令，导入 WorkBuddy ZIP。公开技能市场上架还需遵守其审核流程。

```bash
python3 scripts/package_skill.py
```

ZIP 生成到 `dist/`。不同宿主的安装方式会变化，安装前请核对其官方文档：[Codex](https://developers.openai.com/plugins/concepts/skills)、[Claude](https://code.claude.com/docs/en/skills)、[WorkBuddy](https://open.workbuddy.cn/docs/skill)。

## 4. 网页端与 API

运行 `python3 scripts/web_server.py`，访问 `http://127.0.0.1:8765` 可粘贴 CSV 生成 HTML。AI 应用后端可向本地 `POST /api/analyze` 发送 JSON：`csv`、`title`、`evidence_status`（`simulated` 或 `observed`）、`source_note`；响应是 HTML。调用示例见 [网页接口指南](docs/WEB_API_CN.md)。

此服务只监听本机、无账号体系、无数据持久化，也**不包含模型调用**。接入线上 AI 应用时，需自行实现身份验证、权限、限流、文件留存和模型适配；将 `SKILL.md` 提供给智能体作为分析指令。

## 开发与开源

运行 `python3 -m unittest discover -s tests -v` 检查计算与报告。项目采用 [MIT 许可证](LICENSE)。贡献说明见 [CONTRIBUTING.md](CONTRIBUTING.md)。提交问题时不要上传企业原始数据、凭证或受版权保护的网页快照。

当前版本为 `0.2.0`：已支持英文默认、可选中文、两期经营 CSV 诊断、HTML 报告和本地网页/API；外部平台自动采集、多期趋势与可公开部署的网页服务尚未实现。

准备公开仓库时，请先阅读 [发布检查与步骤](docs/PUBLISHING_CN.md)。
