# Quick commerce in India: can Instamart catch Blinkit?

Blinkit (Eternal) turned profitable in late 2025, while Swiggy's Instamart is still losing around ₹900 crore a quarter. I wanted to understand why, and what Instamart could realistically do about it, using only public numbers.

The data covers Q4 FY25 to Q2 FY27 for Blinkit and Instamart, plus Zepto's FY25 and FY26 results. It comes from company shareholder letters and press releases, and from results coverage in the financial press. Every row in `data/` has its source link.

## What I did

- Compared the two on net order value, adjusted EBITDA margin, sales per dark store per day, and EBITDA per order.
- Looked at incremental margin (change in EBITDA divided by change in sales over the year) to see whether growth is actually making them more profitable.
- Built a simple break-even model for Instamart: EBITDA = contribution margin × GOV − costs below contribution. I ran it for three scenarios and as a Monte Carlo with 20,000 runs.
- Wrote a short memo with a Five Forces view of the industry and what I'd recommend to Swiggy.

## Main findings

| Q2 FY27 | Blinkit | Instamart |
|---|---:|---:|
| Net order value | ₹20,940 Cr | ₹6,954 Cr |
| Adjusted EBITDA | ₹184 Cr | ₹-895 Cr |
| EBITDA % of NOV | 0.9% | -12.9% |
| Dark stores | 2,751 | 1,240 |
| NOV per store per day | ₹8.8 lakh | ₹6.3 lakh |

- Blinkit's share of the two companies' combined NOV went from 67% to 75% in six quarters.
- Over the last year Blinkit turned 3.7% of its extra sales into EBITDA. Instamart's EBITDA got slightly worse while it grew.
- Instamart's contribution margin has improved a lot, from -5.6% to about -1% of GOV. But the costs below that line grew from ₹579 Cr to ₹803 Cr a quarter, which wiped out the gain.
- In the simulation, Instamart breaks even within five years in about 45% of cases, with a median of around ₹10,000 Cr of further losses. Keeping overhead growth to 2% a quarter brings break-even forward by about six quarters.

My view is that Instamart shouldn't try to match Blinkit store for store. It should focus on getting more out of its existing stores, mainly in the cities where it's already strong, and keep overheads under control. More in [memo.md](memo.md).

![EBITDA margin](outputs/charts/02_adj_ebitda_margin.png)

![Contribution vs overheads](outputs/charts/04_instamart_contribution_vs_overheads.png)

## Running it

```
pip install -r requirements.txt
python run_all.py
```

The forward-looking assumptions for the break-even model are in `assumptions.yaml`.

## Notes on the data

- Blinkit reports net order value (NOV) and Swiggy mostly reported gross order value (GOV), which is higher. Where Instamart NOV wasn't given, I calculated it from GOV using Swiggy's reported NOV/GOV ratio. Anything I calculated is listed in the `derived_fields` column.
- These are management-reported segment numbers, not audited, and seven quarters is a short history.
- Sources sometimes disagreed. For example, Instamart's Q1 FY27 contribution margin was reported as both +0.2% and -0.2%. In those cases I used the company's own release.
- Zepto is unlisted, so there's much less data on it.
