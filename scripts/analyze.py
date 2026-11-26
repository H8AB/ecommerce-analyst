#!/usr/bin/env python3
"""Validate a normalized ecommerce CSV and render a standalone decision report."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from html import escape
from pathlib import Path
import re
from report_visuals import VISUAL_CSS, render_site_visuals

TEXT = ("platform", "site", "currency", "category", "period", "sku")
NUM = ("visits", "orders", "units", "gross_revenue", "discounts", "refunds", "cogs", "platform_fees", "fulfillment", "ad_spend", "stockout_days")


def load_stream(stream):
    reader = csv.DictReader(stream)
    missing = set(TEXT + NUM) - set(reader.fieldnames or [])
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    rows = []
    seen = set()
    currencies = {}
    for line, raw in enumerate(reader, 2):
        item = {key: (raw[key] or "").strip() for key in TEXT}
        if any(not value for value in item.values()):
            raise ValueError(f"Line {line}: required text is empty")
        if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", item["period"]):
            raise ValueError(f"Line {line}: period must be YYYY-MM")
        if not re.fullmatch(r"[A-Z]{3}", item["currency"]):
            raise ValueError(f"Line {line}: currency must be a three-letter ISO code")
        grain = tuple(item[key] for key in ("platform", "site", "category", "period", "sku"))
        if grain in seen:
            raise ValueError(f"Line {line}: duplicate grain {grain}")
        seen.add(grain)
        site = (item["platform"], item["site"])
        if site in currencies and currencies[site] != item["currency"]:
            raise ValueError(f"Line {line}: multiple currencies for {site}")
        currencies[site] = item["currency"]
        for key in NUM:
            try:
                item[key] = Decimal((raw[key] or "").strip())
            except InvalidOperation:
                raise ValueError(f"Line {line}: invalid {key}") from None
            if not item[key].is_finite() or item[key] < 0:
                raise ValueError(f"Line {line}: {key} must be finite and nonnegative")
            if key in ("visits", "orders", "units", "stockout_days") and item[key] != item[key].to_integral_value():
                raise ValueError(f"Line {line}: {key} must be an integer")
        if item["orders"] > item["visits"]:
            raise ValueError(f"Line {line}: orders exceed visits; check metric definitions")
        if item["discounts"] + item["refunds"] > item["gross_revenue"]:
            raise ValueError(f"Line {line}: discounts + refunds exceed gross revenue")
        rows.append(item)
    if not rows:
        raise ValueError("CSV contains no data rows")
    return rows


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return load_stream(stream)


def aggregate(rows, keys):
    groups = defaultdict(lambda: {k: Decimal(0) for k in NUM})
    for row in rows:
        target = groups[tuple(row[k] for k in keys)]
        for k in NUM:
            target[k] += row[k]
    return groups


def calc(group):
    net = group["gross_revenue"] - group["discounts"] - group["refunds"]
    contribution = net - sum((group[k] for k in ("cogs", "platform_fees", "fulfillment", "ad_spend")), Decimal(0))
    return {"net": net, "contribution": contribution,
            "margin": contribution / net if net else None,
            "conversion": group["orders"] / group["visits"] if group["visits"] else None,
            "ad_ratio": group["ad_spend"] / net if net else None,
            "refund_ratio": group["refunds"] / group["gross_revenue"] if group["gross_revenue"] else None}


def money(n, currency):
    decimals = 0 if n == n.to_integral_value() else 2
    return f"{currency} {n:,.{decimals}f}"


def pct(n):
    return "—" if n is None else f"{n * 100:.1f}%"


def pp(new, old):
    return "—" if new is None or old is None else f"{(new - old) * 100:+.2f} 个百分点"


def rel(new, old):
    return "—" if old <= 0 else f"{(new / old - 1) * 100:+.1f}%"


def make_report_zh(rows, title, status, source_note):
    if status not in ("simulated", "observed"):
        raise ValueError("evidence status must be simulated or observed")
    if not title.strip() or not source_note.strip():
        raise ValueError("title and source note are required")
    sites = aggregate(rows, ("platform", "site", "currency", "period"))
    categories = aggregate(rows, ("platform", "site", "currency", "category", "period"))
    site_keys = sorted({key[:3] for key in sites})
    periods = sorted({row["period"] for row in rows})
    if len(periods) != 2:
        raise ValueError("This renderer compares exactly two periods; provide two YYYY-MM periods")
    old_p, new_p = periods
    for key in site_keys:
        if (key + (old_p,)) not in sites or (key + (new_p,)) not in sites:
            raise ValueError(f"Site {key} lacks one comparison period")
    badge = "模拟案例 · 非真实市场结论" if status == "simulated" else "用户提供数据 · 请核对来源口径"
    evidence_notice = ("本报告只展示分析方法，不代表真实平台市场或企业业绩。" if status == "simulated"
                       else "本报告依据用户提供的记录；结论受来源口径、覆盖范围与未计入费用限制。")
    category_note = ("品类名称是演示映射；真实分析需核对各平台类目树是否等价。" if status == "simulated"
                     else "跨平台品类名称可能同名不同义；比较前须核对类目树与商品映射。")
    cards, table_rows, findings, actions, decisions = [], [], [], [], []
    for platform, site, currency in site_keys:
        key = (platform, site, currency)
        before, after = sites[key + (old_p,)], sites[key + (new_p,)]
        b, a = calc(before), calc(after)
        label = f"{platform} {site}"
        delta = a["contribution"] - b["contribution"]
        direction = "上升" if delta >= 0 else "下降"
        decisions.append(f"{label} 贡献{direction} {money(abs(delta), currency)}")
        cards.append(f'<div class="card"><div class="eyebrow">{escape(label)} · {escape(currency)}</div><strong>{money(a["contribution"], currency)}</strong><p>{new_p} 贡献利润，较上期 {rel(a["contribution"], b["contribution"])}；{direction} {money(abs(delta), currency)}</p></div>')
        table_rows.append(f'<tr><th scope="row">{escape(label)}<small>{escape(currency)}</small></th><td>{money(b["net"], currency)}</td><td>{money(a["net"], currency)}</td><td>{money(b["contribution"], currency)}</td><td>{money(a["contribution"], currency)}</td><td>{rel(a["contribution"], b["contribution"])}</td><td>{pct(b["conversion"])} → {pct(a["conversion"])}</td><td>{pct(b["ad_ratio"])} → {pct(a["ad_ratio"])}</td></tr>')
        facts = (f'{escape(label)}：贡献利润 {money(b["contribution"], currency)} → {money(a["contribution"], currency)}（{rel(a["contribution"], b["contribution"])}）；'
                 f'净收入 {rel(a["net"], b["net"])}，广告费 {rel(after["ad_spend"], before["ad_spend"])}，订单转化率 {pct(b["conversion"])} → {pct(a["conversion"])}（{pp(a["conversion"], b["conversion"])}），SKU 缺货天数合计 {before["stockout_days"]:.0f} → {after["stockout_days"]:.0f}。')
        bridge = (f'贡献变动拆解：净收入变化 {money(a["net"] - b["net"], currency)}；'
                  f'销货成本变化 {money(after["cogs"] - before["cogs"], currency)}；'
                  f'平台费变化 {money(after["platform_fees"] - before["platform_fees"], currency)}；'
                  f'履约费变化 {money(after["fulfillment"] - before["fulfillment"], currency)}；'
                  f'广告费变化 {money(after["ad_spend"] - before["ad_spend"], currency)}。')
        findings.append(f'<li><strong>{escape(label)}</strong><p>{facts} {bridge} 这是会计口径拆解，不能单独证明广告或页面是原因。</p></li>')
        if delta < 0:
            ad_up = after["ad_spend"] > before["ad_spend"]
            conversion_down = a["conversion"] is not None and b["conversion"] is not None and a["conversion"] < b["conversion"]
            if ad_up and conversion_down:
                focus = "排查广告增量与转化下滑"
                inventory_check = "同时核查缺货是否影响转化。" if after["stockout_days"] > before["stockout_days"] else ""
                test = "由投放和商品运营负责人按 SKU、广告组拆分花费、访问与订单；对低效组合做小规模预算测试。" + inventory_check + "成功指标：测试组贡献高于当前基线，订单转化率不继续下降。"
            else:
                focus = "定位贡献下降的实际来源"
                test = "由财务与品类负责人按 SKU 核对收入、折扣、退款和各项费用，再针对变化最大的项目设计小规模测试。成功指标：测试组贡献高于当前基线。"
            actions.append(f'<li><span class="priority">优先验证</span><strong>{escape(label)}：{focus}</strong><p>{test}停止条件：连续两个完整观察周期贡献继续下降。</p></li>')
        else:
            actions.append(f'<li><span class="priority">控制扩量</span><strong>{escape(label)}：验证增长是否可复制</strong><p>由品类和库存负责人确认增长 SKU 的供给、退款与履约能力，再逐步扩量。成功指标：增量贡献为正且贡献率未明显恶化。停止条件：缺货天数或退款金额比率持续上升。</p></li>')
    category_rows = []
    for platform, site, currency, category in sorted({key[:4] for key in categories}):
        b = categories.get((platform, site, currency, category, old_p))
        a = categories.get((platform, site, currency, category, new_p))
        bm, am = calc(b) if b else None, calc(a) if a else None
        old_value = money(bm["contribution"], currency) if bm else "—"
        new_value = money(am["contribution"], currency) if am else "—"
        change = rel(am["contribution"], bm["contribution"]) if bm and am else "仅一期出现"
        margin = pct(am["margin"]) if am else "—"
        refund = pct(am["refund_ratio"]) if am else "—"
        stockouts = f'{a["stockout_days"]:.0f}' if a else "—"
        category_rows.append(f'<tr><th scope="row">{escape(platform)} {escape(site)}<small>{escape(category)}</small></th><td>{old_value}</td><td>{new_value}</td><td>{change}</td><td>{margin}</td><td>{refund}</td><td>{stockouts}</td></tr>')
        if not bm or not am:
            actions.append(f'<li><span class="priority">口径核查</span><strong>{escape(platform)} {escape(site)}：{escape(category)} 只在一个期间出现</strong><p>先确认新品上架、下架、类目迁移或数据缺口，再解释品类变化；当前不计算该品类同比例变化。</p></li>')
            continue
        overall_old = calc(sites[(platform, site, currency, old_p)])["contribution"]
        overall_new = calc(sites[(platform, site, currency, new_p)])["contribution"]
        if am["contribution"] < bm["contribution"] and overall_new >= overall_old:
            actions.append(f'<li><span class="priority">品类复核</span><strong>{escape(platform)} {escape(site)}：{escape(category)} 未跟随站点增长</strong><p>该品类贡献从 {money(bm["contribution"], currency)} 降至 {money(am["contribution"], currency)}。由品类负责人检查 SKU 流量、定价、投放和库存，再决定是否保留预算。成功指标：该品类贡献回到上期水平；停止条件：改善尝试后贡献仍为负向变化。</p></li>')
    title_safe = escape(title)
    source_safe = escape(source_note)
    summary = "；".join(escape(item) for item in decisions) + "。先处理下降项，再验证增长项的供给与费用承受能力。不同币种分别判断。"
    css = """*{box-sizing:border-box}body{margin:0;background:#f4f6f8;color:#16212b;font:16px/1.6 system-ui,-apple-system,'Segoe UI',sans-serif}header{background:#102a43;color:#fff;padding:42px max(24px,calc((100vw - 1120px)/2))}main{max-width:1120px;margin:auto;padding:24px}h1{font-size:clamp(2rem,4vw,3.2rem);line-height:1.15;margin:12px 0}h2{font-size:1.45rem;margin:0 0 16px}.subtitle{color:#bcd0df}.badge{display:inline-block;background:#fff0ba;color:#493800;padding:5px 12px;border-radius:20px;font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}.card,section{background:white;border-radius:16px;box-shadow:0 2px 10px #112a3d0d}.card{padding:22px}.card strong{display:block;font-size:1.9rem;line-height:1.2;margin:10px 0}.card p{margin:0;color:#4a5967}.eyebrow{font-size:.85rem;text-transform:uppercase;letter-spacing:.04em;color:#396283;font-weight:700}section{margin:20px 0;padding:26px}.lead{font-size:1.12rem;max-width:78ch}.notice{background:#fff5db;border-left:4px solid #ba7700;padding:12px 16px;border-radius:6px}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;min-width:780px}th,td{text-align:left;padding:12px;border-bottom:1px solid #dce4ea;white-space:nowrap}thead{background:#e8f1f7}tbody th{font-weight:700}small{display:block;font-weight:400;color:#5c6c79;white-space:normal}ol{padding-left:24px}li{padding:8px 0}li p{margin:5px 0 0;color:#425361}.priority{display:inline-block;background:#def0e8;color:#0b5a37;border-radius:5px;padding:1px 8px;margin-right:8px;font-size:.8rem;font-weight:700}footer{max-width:1120px;margin:20px auto 40px;padding:0 24px;color:#546270;font-size:.9rem}a{color:#1264a3}@media(max-width:600px){header{padding:28px 20px}main{padding:12px}section{padding:20px}table{font-size:.88rem}}"""
    css += VISUAL_CSS
    visuals = render_site_visuals(sites, old_p, new_p, calc, money, pct, "zh")
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title_safe}</title><style>{css}</style></head><body>
<header><span class="badge">{badge}</span><h1>{title_safe}</h1><p class="subtitle">{old_p} 对比 {new_p} · {len(site_keys)} 个平台站点 · {len(rows)} 条 SKU 月度记录</p></header>
<main><section><h2>决策摘要</h2><p class="lead">{summary}</p><div class="notice"><strong>证据状态：</strong>{badge}。{source_safe} {evidence_notice}</div></section>
<div class="grid">{''.join(cards)}</div>
{visuals}
<section><h2>口径与范围</h2><p>每行代表平台、站点、品类、月份和 SKU。净收入＝销售额－折扣－退款；贡献利润＝净收入－销货成本－平台费－履约费－广告费。未计税费、固定开支及未提供的成本，因此贡献利润不等于净利润。转化率＝订单／访问；广告费率＝广告费／净收入。页面未提供广告归因收入，故不计算 ROAS。</p></section>
<section><h2>站点对比</h2><div class="table-wrap"><table><thead><tr><th>平台站点</th><th>{old_p} 净收入</th><th>{new_p} 净收入</th><th>{old_p} 贡献</th><th>{new_p} 贡献</th><th>贡献变化</th><th>订单转化率</th><th>广告费率</th></tr></thead><tbody>{''.join(table_rows)}</tbody></table></div></section>
<section><h2>经营诊断</h2><ol>{''.join(findings)}</ol></section>
<section><h2>品类切片</h2><div class="table-wrap"><table><thead><tr><th>平台站点 / 品类</th><th>{old_p} 贡献</th><th>{new_p} 贡献</th><th>变化</th><th>{new_p} 贡献率</th><th>{new_p} 退款金额比</th><th>{new_p} SKU缺货天数</th></tr></thead><tbody>{''.join(category_rows)}</tbody></table></div><p>{category_note} SKU 缺货天数是各 SKU 的天数相加，并非站点缺货的日历天数。</p></section>
<section><h2>下一步行动</h2><ol>{''.join(actions)}</ol></section>
<section><h2>来源与限制</h2><p>{source_safe}</p><p>来源记录：{len(rows)} 行 CSV，{len(site_keys)} 个平台站点，{old_p} 与 {new_p} 两个月份标签；是否覆盖完整月份取决于原始数据说明。当前输入不含市场搜索结果、竞品详情、广告归因、税费和固定开支；因此无法判断全市场需求、精确广告回报或净利润。报告中的建议是待验证的经营假设。</p></section></main><footer>由电商分析师生成 · 可离线打开 · 输入字段及计算口径见技能包 references/data-contract.md</footer></body></html>'''


def make_report_en(rows, title, status, source_note):
    if status not in ("simulated", "observed"):
        raise ValueError("evidence status must be simulated or observed")
    if not title.strip() or not source_note.strip():
        raise ValueError("title and source note are required")
    sites = aggregate(rows, ("platform", "site", "currency", "period"))
    categories = aggregate(rows, ("platform", "site", "currency", "category", "period"))
    site_keys = sorted({key[:3] for key in sites})
    periods = sorted({row["period"] for row in rows})
    if len(periods) != 2:
        raise ValueError("This renderer compares exactly two periods; provide two YYYY-MM periods")
    old_p, new_p = periods
    for key in site_keys:
        if (key + (old_p,)) not in sites or (key + (new_p,)) not in sites:
            raise ValueError(f"Site {key} lacks one comparison period")
    badge = "Simulated example · not a real market finding" if status == "simulated" else "User-provided data · verify source definitions"
    evidence_notice = ("This report demonstrates an analysis method; it does not describe actual marketplace or company performance."
                       if status == "simulated" else "Findings depend on the supplied records, their coverage, and costs that may be omitted.")
    category_note = ("Category names are demonstration mappings; verify platform taxonomies before using real data."
                     if status == "simulated" else "Identical category names across platforms may mean different things; verify taxonomy and product mapping.")
    cards, table_rows, findings, actions, decisions = [], [], [], [], []
    for platform, site, currency in site_keys:
        key = (platform, site, currency)
        before, after = sites[key + (old_p,)], sites[key + (new_p,)]
        b, a = calc(before), calc(after)
        label = f"{platform} {site}"
        delta = a["contribution"] - b["contribution"]
        direction = "rose" if delta >= 0 else "fell"
        decisions.append(f"{label} contribution {direction} by {money(abs(delta), currency)}")
        cards.append(f'<div class="card"><div class="eyebrow">{escape(label)} · {escape(currency)}</div><strong>{money(a["contribution"], currency)}</strong><p>{new_p} contribution; {rel(a["contribution"], b["contribution"])} versus prior period; {direction} by {money(abs(delta), currency)}</p></div>')
        table_rows.append(f'<tr><th scope="row">{escape(label)}<small>{escape(currency)}</small></th><td>{money(b["net"], currency)}</td><td>{money(a["net"], currency)}</td><td>{money(b["contribution"], currency)}</td><td>{money(a["contribution"], currency)}</td><td>{rel(a["contribution"], b["contribution"])}</td><td>{pct(b["conversion"])} → {pct(a["conversion"])}</td><td>{pct(b["ad_ratio"])} → {pct(a["ad_ratio"])}</td></tr>')
        conversion_delta = "—" if a["conversion"] is None or b["conversion"] is None else f'{(a["conversion"] - b["conversion"]) * 100:+.2f} percentage points'
        facts = (f'{escape(label)}: contribution {money(b["contribution"], currency)} → {money(a["contribution"], currency)} ({rel(a["contribution"], b["contribution"])}); '
                 f'net revenue {rel(a["net"], b["net"])}, ad spend {rel(after["ad_spend"], before["ad_spend"])}, order conversion {pct(b["conversion"])} → {pct(a["conversion"])} ({conversion_delta}), '
                 f'and summed SKU stockout days {before["stockout_days"]:.0f} → {after["stockout_days"]:.0f}.')
        bridge = (f'Contribution bridge: net revenue change {money(a["net"] - b["net"], currency)}; '
                  f'COGS change {money(after["cogs"] - before["cogs"], currency)}; platform fee change {money(after["platform_fees"] - before["platform_fees"], currency)}; '
                  f'fulfillment cost change {money(after["fulfillment"] - before["fulfillment"], currency)}; ad spend change {money(after["ad_spend"] - before["ad_spend"], currency)}.')
        findings.append(f'<li><strong>{escape(label)}</strong><p>{facts} {bridge} This accounting bridge alone cannot establish whether ads or page changes caused the result.</p></li>')
        if delta < 0:
            ad_up = after["ad_spend"] > before["ad_spend"]
            conversion_down = a["conversion"] is not None and b["conversion"] is not None and a["conversion"] < b["conversion"]
            if ad_up and conversion_down:
                focus = "Investigate incremental ad spend and lower conversion"
                stockout_check = " Also check whether stockouts affected conversion." if after["stockout_days"] > before["stockout_days"] else ""
                test = ("The advertising and merchandising owners should split spend, visits, and orders by SKU and ad group, then run a small budget test on weak combinations."
                        + stockout_check + " Success: test-group contribution exceeds the current baseline without further conversion decline.")
            else:
                focus = "Locate the actual source of contribution decline"
                test = "Finance and category owners should reconcile SKU revenue, discounts, refunds, and costs, then test the largest change. Success: test-group contribution exceeds the current baseline."
            actions.append(f'<li><span class="priority">Validate first</span><strong>{escape(label)}: {focus}</strong><p>{test} Stop if contribution keeps falling for two complete observation periods.</p></li>')
        else:
            actions.append(f'<li><span class="priority">Scale carefully</span><strong>{escape(label)}: check whether growth is repeatable</strong><p>Category and inventory owners should confirm supply, refunds, and fulfillment capacity for the growing SKUs before scaling. Success: positive incremental contribution without material margin deterioration. Stop if stockouts or refund ratio continue rising.</p></li>')
    category_rows = []
    for platform, site, currency, category in sorted({key[:4] for key in categories}):
        b = categories.get((platform, site, currency, category, old_p))
        a = categories.get((platform, site, currency, category, new_p))
        bm, am = calc(b) if b else None, calc(a) if a else None
        old_value = money(bm["contribution"], currency) if bm else "—"
        new_value = money(am["contribution"], currency) if am else "—"
        change = rel(am["contribution"], bm["contribution"]) if bm and am else "One period only"
        margin = pct(am["margin"]) if am else "—"
        refund = pct(am["refund_ratio"]) if am else "—"
        stockouts = f'{a["stockout_days"]:.0f}' if a else "—"
        category_rows.append(f'<tr><th scope="row">{escape(platform)} {escape(site)}<small>{escape(category)}</small></th><td>{old_value}</td><td>{new_value}</td><td>{change}</td><td>{margin}</td><td>{refund}</td><td>{stockouts}</td></tr>')
        if not bm or not am:
            actions.append(f'<li><span class="priority">Check coverage</span><strong>{escape(platform)} {escape(site)}: {escape(category)} appears in only one period</strong><p>Check launches, delistings, taxonomy changes, and missing records before interpreting its change; no percentage change is computed.</p></li>')
            continue
        overall_old = calc(sites[(platform, site, currency, old_p)])["contribution"]
        overall_new = calc(sites[(platform, site, currency, new_p)])["contribution"]
        if am["contribution"] < bm["contribution"] and overall_new >= overall_old:
            actions.append(f'<li><span class="priority">Review category</span><strong>{escape(platform)} {escape(site)}: {escape(category)} lagged site growth</strong><p>Contribution fell from {money(bm["contribution"], currency)} to {money(am["contribution"], currency)}. The category owner should inspect SKU traffic, pricing, ads, and inventory before retaining the budget. Success: contribution returns to its previous level. Stop if the test leaves contribution declining.</p></li>')
    title_safe, source_safe = escape(title), escape(source_note)
    summary = "; ".join(escape(item) for item in decisions) + ". Investigate declines first, then verify supply and cost capacity for growth. Evaluate currencies separately."
    css = """*{box-sizing:border-box}body{margin:0;background:#f4f6f8;color:#16212b;font:16px/1.6 system-ui,-apple-system,'Segoe UI',sans-serif}header{background:#102a43;color:#fff;padding:42px max(24px,calc((100vw - 1120px)/2))}main{max-width:1120px;margin:auto;padding:24px}h1{font-size:clamp(2rem,4vw,3.2rem);line-height:1.15;margin:12px 0}h2{font-size:1.45rem;margin:0 0 16px}.subtitle{color:#bcd0df}.badge{display:inline-block;background:#fff0ba;color:#493800;padding:5px 12px;border-radius:20px;font-weight:700}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}.card,section{background:white;border-radius:16px;box-shadow:0 2px 10px #112a3d0d}.card{padding:22px}.card strong{display:block;font-size:1.9rem;line-height:1.2;margin:10px 0}.card p{margin:0;color:#4a5967}.eyebrow{font-size:.85rem;text-transform:uppercase;letter-spacing:.04em;color:#396283;font-weight:700}section{margin:20px 0;padding:26px}.lead{font-size:1.12rem;max-width:78ch}.notice{background:#fff5db;border-left:4px solid #ba7700;padding:12px 16px;border-radius:6px}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;min-width:780px}th,td{text-align:left;padding:12px;border-bottom:1px solid #dce4ea;white-space:nowrap}thead{background:#e8f1f7}tbody th{font-weight:700}small{display:block;font-weight:400;color:#5c6c79;white-space:normal}ol{padding-left:24px}li{padding:8px 0}li p{margin:5px 0 0;color:#425361}.priority{display:inline-block;background:#def0e8;color:#0b5a37;border-radius:5px;padding:1px 8px;margin-right:8px;font-size:.8rem;font-weight:700}footer{max-width:1120px;margin:20px auto 40px;padding:0 24px;color:#546270;font-size:.9rem}a{color:#1264a3}@media(max-width:600px){header{padding:28px 20px}main{padding:12px}section{padding:20px}table{font-size:.88rem}}"""
    css += VISUAL_CSS
    visuals = render_site_visuals(sites, old_p, new_p, calc, money, pct, "en")
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title_safe}</title><style>{css}</style></head><body>
<header><span class="badge">{badge}</span><h1>{title_safe}</h1><p class="subtitle">{old_p} vs {new_p} · {len(site_keys)} marketplace sites · {len(rows)} SKU-month records</p></header>
<main><section><h2>Decision summary</h2><p class="lead">{summary}</p><div class="notice"><strong>Evidence status:</strong> {badge}. {source_safe} {evidence_notice}</div></section>
<div class="grid">{''.join(cards)}</div>
{visuals}
<section><h2>Definitions and scope</h2><p>Each row represents a platform, site, category, month, and SKU. Net revenue = gross revenue − discounts − refunds. Contribution = net revenue − COGS − platform fees − fulfillment − ad spend. It excludes tax, fixed expenses, and unprovided costs, so contribution is not net profit. Order conversion = orders / visits; ad spend ratio = ad spend / net revenue. Ad-attributed revenue is absent, so ROAS is not calculated.</p></section>
<section><h2>Site comparison</h2><div class="table-wrap"><table><thead><tr><th>Marketplace site</th><th>{old_p} net revenue</th><th>{new_p} net revenue</th><th>{old_p} contribution</th><th>{new_p} contribution</th><th>Contribution change</th><th>Order conversion</th><th>Ad spend ratio</th></tr></thead><tbody>{''.join(table_rows)}</tbody></table></div></section>
<section><h2>Operating diagnosis</h2><ol>{''.join(findings)}</ol></section>
<section><h2>Category view</h2><div class="table-wrap"><table><thead><tr><th>Site / category</th><th>{old_p} contribution</th><th>{new_p} contribution</th><th>Change</th><th>{new_p} margin</th><th>{new_p} refund amount ratio</th><th>{new_p} summed SKU stockout days</th></tr></thead><tbody>{''.join(category_rows)}</tbody></table></div><p>{category_note} Summed SKU stockout days are not calendar days of site-wide stockout.</p></section>
<section><h2>Recommended actions</h2><ol>{''.join(actions)}</ol></section>
<section><h2>Sources and limits</h2><p>{source_safe}</p><p>Source ledger: {len(rows)} CSV rows, {len(site_keys)} marketplace sites, period labels {old_p} and {new_p}. Whether they cover complete months depends on the source note. Inputs do not contain market search results, competitor detail, ad attribution, tax, or fixed expenses; they cannot establish total market demand, exact ad return, or net profit. Recommendations are operating hypotheses to test.</p></section></main><footer>Generated by Ecommerce Analyst · Opens offline · Field definitions in references/data-contract.md</footer></body></html>'''


def make_report(rows, title, status, source_note, lang="en"):
    if lang == "en":
        return make_report_en(rows, title, status, source_note)
    if lang == "zh":
        return make_report_zh(rows, title, status, source_note)
    raise ValueError("lang must be en or zh")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--evidence-status", required=True, choices=("simulated", "observed"))
    parser.add_argument("--source-note", required=True)
    parser.add_argument("--lang", choices=("en", "zh"), default="en", help="Report language; English is the default")
    args = parser.parse_args()
    rows = load(args.input)
    report = make_report(rows, args.title, args.evidence_status, args.source_note, args.lang)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report, encoding="utf-8")
    print(f"Wrote {args.output} from {len(rows)} rows")


if __name__ == "__main__":
    main()
