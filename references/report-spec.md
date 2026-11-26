# HTML report specification

Default is a standalone UTF-8 `.html` with inline CSS, responsive layout, accessible contrast, semantic headings, and tables that remain readable on narrow screens. No CDN or external fonts are required.
English is the default display language. Chinese is an optional output when the user requests it. Keep source terms and user-provided labels in their original language when translation would change meaning.
The report should combine data visuals and concise narrative. Every chart needs an explicit unit, period, comparison basis, alt text or accessible label, and a note separating observation from possible cause. Build charts from the same validated numbers used in the tables; avoid decorative graphics or implied cross-currency totals. Keep actions tied to an owner/function, bounded test, success measure, review window, and stop condition when evidence permits.

Required when evidence permits:

1. Decision question, period, platform/site/category scope, and a prominent observed/simulated status.
2. Executive conclusion with decision and confidence/coverage note.
3. Source and metric definitions before fine-grained interpretation.
4. Site-level comparison with currency, units, denominator, and period.
5. Evidence-backed diagnostic findings with numeric deltas and caveats.
6. Action list with owner/function, next test, success measure, and stop condition.
7. Source ledger and limitations; link live claims to original records where available.

Show `—` for unavailable rates. Do not show false precision, make causal claims from a before/after comparison, or give a single cross-currency revenue total. Escape untrusted input when rendering HTML.
