# K-pop & Anime Merch Shop

**Pitch:** A small shop for K-pop and anime fans: albums, photocards, manga, figures and keychains. This repository analyses our first month of sales (2-29 November 2026).

**Note:** the data is simulated for a class assignment. Prices are for study, and the products can be budget or unofficial merch.

## How to run

```
pip install pandas openpyxl matplotlib
python report.py
```

`report.py` reads `data.csv` and saves `report.xlsx`, `chart.png` and `alerts.txt`.

## Chart

![chart](chart.png)

## Investor update

**What works:** K-pop generated 53,800 som, while Anime generated 38,800 som. K-pop was our most profitable category.

**What doesn't work:** In week 4, K-pop revenue dropped to 4,800 som, a 71% decrease compared to the average of the previous three weeks.

**Next month:** I will introduce special offers and bundles for K-pop products during the last week of the month to increase sales and prevent another drop.

**Working with AI:** At first, the chart idea was to compare total K-pop and Anime sales. However, this chart could not show the drop in K-pop sales at the end of the month. We used a weekly chart instead, which helped us identify the 71% decrease in week 4. I noticed this because the first chart showed only total sales, but my problem was about sales changes over time.
