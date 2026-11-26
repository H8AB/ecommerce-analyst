# Data contract

The included renderer accepts UTF-8 CSV at one row per `platform,site,category,period,sku` grain. `period` is `YYYY-MM`; all rows for a site and period should cover the same calendar window. A site is a marketplace or country code, not a delivery destination inferred from a URL.

Required text: `platform,site,currency,category,period,sku`.

Required nonnegative numbers: `visits,orders,units,gross_revenue,discounts,refunds,cogs,platform_fees,fulfillment,ad_spend,stockout_days`.

`stockout_days` is the number of days that **this SKU** was unavailable in the period. Summing it across SKUs gives SKU stockout days, not the number of calendar days the whole site was out of stock.

Use the platform's definitions consistently. `gross_revenue` is before discounts and refunds; discounts and refunds must not already be subtracted. `cogs` is the cost of sold units, not purchased inventory. `visits` is traffic to the same product and period. Ad spend is total spend attributed to that row and period; do not call gross revenue / ad spend ROAS unless the revenue is ad-attributed.

Calculated metrics:

- Net revenue = gross revenue − discounts − refunds.
- Contribution = net revenue − COGS − platform fees − fulfillment − ad spend. It excludes taxes, overhead, and any unlisted expense; do not call it net profit.
- Contribution margin = contribution / net revenue, when net revenue > 0.
- Order conversion = orders / visits, when visits > 0.
- Ad spend ratio = ad spend / net revenue, when net revenue > 0.
- Refund ratio = refunds / gross revenue, when gross revenue > 0. This is a value ratio, not a return-order rate.

External catalog data usually cannot populate visits, orders, COGS, fees, and ad spend. Keep external and internal records in separate tables until the entity, period, and metric definitions align. Every report should retain a source manifest with effective date, capture date, coverage, raw URL/file, and any query or sampling parameters.
