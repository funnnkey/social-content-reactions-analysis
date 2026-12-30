#!/usr/bin/env python3
"""Clean the raw social content reactions workbook into an analysis-ready CSV.

Usage:
    python scripts/clean_data.py path/to/raw_workbook.xlsx

The raw workbook is a single sheet with an export index column, a text score
field and a mixed-format timestamp. This script produces
data/content_reactions_clean.csv with predictable types and column names, and
prints the checks it ran so the cleaning is auditable.
"""
import sys
import pandas as pd

RAW = sys.argv[1] if len(sys.argv) > 1 else "data/raw_content_reactions.xlsx"
OUT = "data/content_reactions_clean.csv"

df = pd.read_excel(RAW, sheet_name=0)

# 1. Drop the unnamed export index column.
df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

# 2. Predictable column names.
df = df.rename(columns={
    "Content ID": "content_id",
    "Reaction Type": "reaction_type",
    "Datetime": "reacted_at",
    "Month": "month_label",
    "Content Type": "content_type",
    "Category": "category",
    "Sentiment": "sentiment",
    "Score": "score",
})

# 3. Types.
df["reacted_at"] = pd.to_datetime(df["reacted_at"], errors="raise")
df["score"] = pd.to_numeric(
    df["score"].astype(str).str.replace(r"[^0-9.\-]", "", regex=True),
    errors="raise",
).astype("int64")

# 4. Text fields: strip whitespace, keep original casing for display,
#    lowercase the category and sentiment keys so grouping is stable.
for col in ["content_id", "reaction_type", "month_label", "content_type"]:
    df[col] = df[col].astype(str).str.strip()
df["category"] = df["category"].astype(str).str.strip().str.lower()
df["sentiment"] = df["sentiment"].astype(str).str.strip().str.lower()

# 5. Checks.
checks = {
    "rows": len(df),
    "duplicate_rows": int(df.duplicated().sum()),
    "duplicate_reactions": int(
        df.duplicated(subset=["content_id", "reaction_type", "reacted_at"]).sum()
    ),
    "nulls": int(df.isna().sum().sum()),
    "month_label_mismatches": int(
        (df["reacted_at"].dt.month_name() != df["month_label"]).sum()
    ),
}
for k, v in checks.items():
    print(f"{k}: {v}")

df = df.sort_values(["reacted_at", "content_id"]).reset_index(drop=True)
df.to_csv(OUT, index=False)
print(f"wrote {OUT} ({len(df)} rows, {len(df.columns)} columns)")
