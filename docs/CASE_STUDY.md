# Case study: insulated drinkware across two sites

**Entirely synthetic.** The eight SKU-month rows in `examples/sample-operations.csv` cover September and October 2026. Amazon US uses USD; Shopee MY uses MYR. This case demonstrates the method and makes no claim about actual marketplaces or businesses.

## Decision question

How did operating contribution change at each site? What should the team investigate first, and where can it test additional resources?

## Definitions

Net revenue = gross revenue − discounts − refunds. Contribution = net revenue − COGS − platform fees − fulfillment − ad spend. Contribution excludes tax and fixed expenses, so it is not net profit. Order conversion = orders / visits. Each site's currency stays separate.

## Findings from the synthetic records

- **Amazon US:** Contribution fell from USD 3,820 to USD 2,320, a 39.3% decline. Net revenue moved from USD 18,000 to USD 17,850, while ad spend rose from USD 2,500 to USD 3,700. Order conversion moved from 3.81% to 3.35%, and summed SKU stockout days rose from one to two. The accounting bridge assigns USD 1,200 of the change to higher ad spend, but does not prove ads caused the decline. The next test should split spend and conversion by SKU and ad group, check stockouts, and try a small budget adjustment.
- **Shopee MY:** Contribution rose from MYR 14,280 to MYR 17,510, or 22.6%. Insulated bottle contribution rose from MYR 9,860 to MYR 13,460; tumbler contribution fell from MYR 4,420 to MYR 4,050. Confirm bottle supply and fulfillment before scaling, while reviewing tumblers separately from the overall site result.

## Limits

Two periods show co-occurring changes. With no ad-attributed revenue, experiment, competitor sample, or consumer data, this case cannot establish whether advertising, product pages, or prices caused the outcome. The report frames actions as tests with success measures and stop conditions. It cannot establish total market size, real profit, or platform rank.

Run the command in the [README](../README.md#run-the-example) to regenerate the [English HTML report](../examples/case-report.html). For the optional Chinese report, see [中文案例说明](CASE_STUDY_CN.md) and [中文 HTML](../examples/case-report.zh-CN.html).

The report's site charts show the signed accounting effect of net revenue and four cost lines on contribution. Amazon's USD 1,500 decline includes USD 1,200 from higher ad spend under this identity; the chart does not attribute a business cause. Conversion, ad-spend ratio, and stockout signals sit beside that bridge to guide the next validation test. [Open the report directly in a browser](https://h8ab.github.io/ecommerce-analyst/examples/case-report.html).
