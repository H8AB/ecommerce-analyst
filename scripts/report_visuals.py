"""Accessible, dependency-free visual diagnostics for both report languages."""
from html import escape


VISUAL_CSS = """
:root{--ink:#162b38;--muted:#536a78;--line:#d8e3e4;--teal:#087d70;--coral:#c75e48;--navy:#102b3b}
body{background:#edf2f1;color:var(--ink)}
header{background:radial-gradient(circle at 83% 0%,#285c64 0%,#123746 36%,#102b3b 76%);position:relative;overflow:hidden}
header:after{content:'';position:absolute;width:440px;height:440px;border:1px solid #ffffff23;border-radius:50%;right:-90px;top:-250px;pointer-events:none}
header h1{max-width:860px;letter-spacing:-.035em}
main{max-width:1180px;padding-top:30px}
section,.card{border:1px solid var(--line);box-shadow:0 10px 30px #1233420b}
section{margin:22px 0;padding:30px}
section h2{font-size:1.5rem;letter-spacing:-.02em}
.card{border-top:4px solid var(--teal)}
.card:nth-child(2){border-top-color:#b87b45}
.eyebrow{letter-spacing:.09em}
.story-section{background:transparent;border:0;box-shadow:none;padding:4px 0;margin:30px 0}
.story-section>h2{font-size:1.7rem;margin:0 0 6px}
.story-section>.section-intro{color:var(--muted);margin:0 0 18px;max-width:76ch}
.site-story{background:#fff;border:1px solid var(--line);border-radius:18px;padding:27px;margin:18px 0;box-shadow:0 12px 30px #1233420b}
.site-story h3{font-size:1.35rem;margin:4px 0 8px;letter-spacing:-.02em}
.site-story .story-kicker{font-size:.76rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--teal)}
.site-story.is-down .story-kicker{color:var(--coral)}
.site-story .story-lead{color:var(--muted);margin:0 0 20px;max-width:82ch}
.signal-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0 0 20px}
.signal{background:#f3f7f6;border:1px solid #e0e9e8;border-radius:11px;padding:14px 16px}
.signal small{display:block;color:var(--muted);font-weight:700;font-size:.76rem;letter-spacing:.02em}
.signal strong{display:block;font-size:1.35rem;line-height:1.25;margin:5px 0}
.signal span{font-size:.79rem;color:var(--muted)}
.story-body{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(250px,.65fr);gap:20px;align-items:stretch}
.bridge-figure{margin:0;border:1px solid #dfe9e8;border-radius:13px;padding:17px;background:#fcfefd;min-width:0}
.bridge-figure figcaption{font-weight:750;margin:0 0 7px}
.bridge-scroll{overflow-x:auto}
.bridge-chart{display:block;width:100%;min-width:620px;height:auto}
.bridge-figure .chart-note{font-size:.8rem;color:var(--muted);margin:5px 0 0}
.reading{background:#e9f3f1;border-left:4px solid var(--teal);border-radius:10px;padding:18px}
.site-story.is-down .reading{background:#fff2ed;border-left-color:var(--coral)}
.reading h4{font-size:1rem;margin:0 0 9px}
.reading p{font-size:.9rem;line-height:1.58;margin:0 0 11px}
.reading p:last-child{margin-bottom:0}
.reading b{color:var(--ink)}
table{font-size:.88rem}
thead{background:#e8f2f1}
th,td{border-bottom:1px solid #e4ebeb}
.priority{font-size:.72rem;letter-spacing:.03em}
@media(max-width:800px){.story-body{grid-template-columns:1fr}.signal-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:600px){header{padding:30px 20px}.site-story{padding:19px}.signal-grid{grid-template-columns:1fr}.signal strong{font-size:1.2rem}section{padding:22px}.story-section{padding:0}}
"""


def _change_points(new, old, language):
    if new is None or old is None:
        return "—"
    value = f"{(new - old) * 100:+.2f}"
    return value + (" pp" if language == "en" else " 个百分点")


def _bridge_svg(parts, currency, language, money):
    maximum = max((abs(value) for _, value in parts), default=0) or 1
    labels = {
        "en": ("Net revenue", "COGS", "Platform fees", "Fulfillment", "Ad spend"),
        "zh": ("净收入", "销货成本", "平台费", "履约费", "广告费"),
    }[language]
    lines = ['<svg class="bridge-chart" viewBox="0 0 760 235" role="img" aria-label="'
             + ("Contribution change bridge" if language == "en" else "贡献变化拆解图") + '">',
             '<line x1="410" y1="17" x2="410" y2="213" stroke="#95aaa8" stroke-width="1.5"/>']
    for i, ((_, value), label) in enumerate(zip(parts, labels)):
        y = 23 + i * 40
        width = max(2, round(float(abs(value) / maximum) * 190))
        x = 410 if value >= 0 else 410 - width
        color = "#087d70" if value >= 0 else "#c75e48"
        lines.append(f'<text x="8" y="{y + 17}" fill="#314b58" font-size="15">{escape(label)}</text>')
        lines.append(f'<rect x="{x}" y="{y}" width="{width}" height="22" rx="5" fill="{color}"/>')
        lines.append(f'<text x="622" y="{y + 17}" fill="#223b48" font-size="14" font-weight="700">{escape(money(value, currency))}</text>')
    lines.append('</svg>')
    return "".join(lines)


def render_site_visuals(sites, old_p, new_p, calc, money, pct, language):
    en = language == "en"
    keys = sorted({key[:3] for key in sites})
    stories = []
    for platform, site, currency in keys:
        key = (platform, site, currency)
        before, after = sites[key + (old_p,)], sites[key + (new_p,)]
        b, a = calc(before), calc(after)
        delta = a["contribution"] - b["contribution"]
        parts = [
            ("net", a["net"] - b["net"]),
            ("cogs", -(after["cogs"] - before["cogs"])),
            ("platform", -(after["platform_fees"] - before["platform_fees"])),
            ("fulfillment", -(after["fulfillment"] - before["fulfillment"])),
            ("ads", -(after["ad_spend"] - before["ad_spend"])),
        ]
        assert sum(value for _, value in parts) == delta
        label = escape(f"{platform} {site}")
        direction = ("rose" if delta >= 0 else "fell") if en else ("上升" if delta >= 0 else "下降")
        headline = (f"Contribution {direction} by {money(abs(delta), currency)}" if en
                    else f"贡献{direction} {money(abs(delta), currency)}")
        ad_up = after["ad_spend"] > before["ad_spend"]
        conversion_down = a["conversion"] is not None and b["conversion"] is not None and a["conversion"] < b["conversion"]
        if delta < 0 and ad_up and conversion_down:
            reading = ("Ad spend rose while order conversion fell. Segment by SKU and ad group to test whether the extra spend bought useful demand. Check stockouts and listing changes before changing the budget."
                       if en else "广告费增加，同时订单转化率下降。按 SKU 与广告组拆分，检验新增花费是否带来有效需求；调整预算前先核查缺货与商品页变化。")
        elif delta < 0:
            reading = ("Reconcile the largest revenue and cost movements by SKU before proposing a cause. Use a bounded test rather than a site-wide budget change."
                       if en else "先按 SKU 核对收入与费用变化最大的项目，再提出原因假设；优先做有边界的小测试。")
        else:
            reading = ("Growth is recorded in contribution, but supply, returns, and fulfillment capacity determine whether it can be scaled. Review categories that lag the site total."
                       if en else "贡献增长已记录，但扩量仍取决于供货、退款与履约能力；同时复核落后于站点整体的品类。")
        lead = (f"{old_p} to {new_p}. The bars show each accounting component's signed effect on the contribution change; they do not establish causation."
                if en else f"{old_p} 至 {new_p}。条形图展示各会计项目对贡献变动的正负影响，不证明因果。")
        signals = [
            (("Order conversion" if en else "订单转化率"), f'{pct(b["conversion"])} → {pct(a["conversion"])}', _change_points(a["conversion"], b["conversion"], language)),
            (("Ad spend / net revenue" if en else "广告费／净收入"), f'{pct(b["ad_ratio"])} → {pct(a["ad_ratio"])}', _change_points(a["ad_ratio"], b["ad_ratio"], language)),
            (("Summed SKU stockout days" if en else "SKU 缺货天数合计"), f'{before["stockout_days"]:.0f} → {after["stockout_days"]:.0f}', ("not site calendar days" if en else "并非站点日历天数")),
        ]
        signal_html = "".join(f'<div class="signal"><small>{escape(name)}</small><strong>{escape(value)}</strong><span>{escape(note)}</span></div>' for name, value, note in signals)
        chart = _bridge_svg(parts, currency, language, money)
        chart_title = "Contribution bridge" if en else "贡献变动拆解"
        chart_note = (f"Signed effects sum to {money(delta, currency)}. Costs are reversed because higher cost reduces contribution."
                      if en else f"正负影响合计为 {money(delta, currency)}。费用增加会减少贡献，因此符号反向。")
        reading_title = "How to read this" if en else "业务判断"
        next_step = ("Next: assign an owner, compare the same period and definitions, and set a success measure and stop condition."
                     if en else "下一步：指定负责人，按相同周期与口径复核，并设置成功指标和停止条件。")
        stories.append(f'''<article class="site-story {'is-down' if delta < 0 else 'is-up'}">
<div class="story-kicker">{label} · {escape(currency)}</div><h3>{escape(headline)}</h3><p class="story-lead">{escape(lead)}</p>
<div class="signal-grid">{signal_html}</div><div class="story-body"><figure class="bridge-figure"><figcaption>{chart_title}</figcaption><div class="bridge-scroll">{chart}</div><p class="chart-note">{escape(chart_note)}</p></figure>
<aside class="reading"><h4>{reading_title}</h4><p>{escape(reading)}</p><p><b>{escape(next_step)}</b></p></aside></div></article>''')
    title = "What changed at each site" if en else "各站点发生了什么变化"
    intro = ("Amounts remain in each site's currency. The chart separates accounting changes from hypotheses to test."
             if en else "金额保留各站点原币种。图表区分已计算的会计变化和需要验证的假设。")
    return f'<section class="story-section"><h2>{title}</h2><p class="section-intro">{intro}</p>{"".join(stories)}</section>'
