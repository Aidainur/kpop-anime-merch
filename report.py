import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl.styles import Font

# ---------- 1. Read the data ----------
df = pd.read_csv("data.csv", parse_dates=["date"])
start = pd.Timestamp("2026-11-02")                       # Monday of week 1
df["week"] = (df["date"] - start).dt.days // 7 + 1       # week 1..4

# ---------- 2. Summary table: answers the business question ----------
summary = (
    df.groupby("category")
      .agg(sales=("revenue_som", "count"),
           units_sold=("quantity", "sum"),
           total_revenue_som=("revenue_som", "sum"))
      .reset_index()
      .sort_values("total_revenue_som", ascending=False)
)
total_row = pd.DataFrame([{
    "category": "TOTAL",
    "sales": summary["sales"].sum(),
    "units_sold": summary["units_sold"].sum(),
    "total_revenue_som": summary["total_revenue_som"].sum(),
}])
summary = pd.concat([summary, total_row], ignore_index=True)

# ---------- 3. Revenue by week and category (shows the secret problem) ----------
by_week = (
    df.pivot_table(index="week", columns="category",
                   values="revenue_som", aggfunc="sum", fill_value=0)
      .reset_index()
)
by_week = by_week.rename(columns={"K-pop": "kpop_revenue_som",
                                  "Anime": "anime_revenue_som"})
by_week["total_revenue_som"] = by_week["kpop_revenue_som"] + by_week["anime_revenue_som"]

# ---------- 4. Save the Excel report ----------
with pd.ExcelWriter("report.xlsx", engine="openpyxl") as writer:
    summary.to_excel(writer, sheet_name="Summary", index=False)
    by_week.to_excel(writer, sheet_name="By week", index=False)
    for ws in writer.book.worksheets:
        for cell in ws[1]:                                # header row
            cell.font = Font(bold=True)
        for col in ws.columns:                            # column widths
            width = max(len(str(c.value)) for c in col) + 3
            ws.column_dimensions[col[0].column_letter].width = width
        for row in ws.iter_rows(min_row=2):               # money with thousands separator
            for c in row[1:]:
                c.number_format = "#,##0"
    last = writer.book["Summary"].max_row
    for c in writer.book["Summary"][last]:                # bold TOTAL row
        c.font = Font(bold=True)

# ---------- 5. Chart: revenue by week, K-pop vs Anime ----------
kpop = by_week["kpop_revenue_som"]
anime = by_week["anime_revenue_som"]
kpop_usual = kpop[:3].mean()                              # weeks 1-3 average
drop_pct = round((1 - kpop.iloc[3] / kpop_usual) * 100)

x = range(len(by_week))
w = 0.38
fig, ax = plt.subplots(figsize=(8, 5))
b1 = ax.bar([i - w / 2 for i in x], kpop, w, label="K-pop", color="#d6336c")
b2 = ax.bar([i + w / 2 for i in x], anime, w, label="Anime", color="#4263eb")
ax.bar_label(b1, fmt="%d", fontsize=9)
ax.bar_label(b2, fmt="%d", fontsize=9)
ax.set_xticks(list(x))
ax.set_xticklabels([f"Week {i}" for i in by_week["week"]])
ax.set_ylabel("Revenue (som)")
ax.set_title(f"K-pop revenue drops {drop_pct}% in the last week of November")
ax.legend()
plt.tight_layout()
plt.savefig("chart.png", dpi=150)

# ---------- 6. Alert: finds the secret problem ----------
alerts = []
for i in range(1, len(by_week)):
    usual = kpop[:i].mean()                               # average of earlier weeks
    if kpop.iloc[i] < 0.5 * usual:                        # rule: less than half of usual
        week_no = int(by_week["week"].iloc[i])
        first = start + pd.Timedelta(days=(week_no - 1) * 7)
        last_day = first + pd.Timedelta(days=6)
        alerts.append(
            f"ALERT: week {week_no} ({first.date()} to {last_day.date()}): "
            f"K-pop revenue only {int(kpop.iloc[i])} som, "
            f"{round((1 - kpop.iloc[i] / usual) * 100)}% below the usual {int(usual)} som."
        )
with open("alerts.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(alerts) if alerts else "No alerts.")

print(summary.to_string(index=False))
print()
print(by_week.to_string(index=False))
print()
print(open("alerts.txt", encoding="utf-8").read())
