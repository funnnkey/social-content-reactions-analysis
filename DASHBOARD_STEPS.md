# Optional: an interactive Tableau Public version

This is an upgrade, not a prerequisite. The README already ships six static charts built
from the cleaned CSV, and the case study is complete without this. Do this only if a
clickable dashboard is wanted later.

Why Tableau Public: it is free, hosted, and gives a public link anyone can open without an
account. Power BI can do something similar only with a work or school account, and a .pbix
file cannot be opened by a client straight from GitHub.

Time: about an hour the first time.

## 1. Create the account (his own, five minutes)

1. Go to https://public.tableau.com and choose Sign Up. Email or Google both work.
2. It is free. Two things to know before publishing: everything on Tableau Public is public,
   and anyone can download the data behind a published viz. Nothing confidential goes in.

## 2. Install the desktop app

1. Go to https://www.tableau.com/products/public/download and download Tableau Public for
   Windows or Mac. It is free.
2. Open it and sign in with the account from step 1.

## 3. Load the data

1. Connect > Text file > `data/content_reactions_clean.csv`.
2. Check the field types in the data pane: `reacted_at` should be Date & Time, `score`
   Number (whole), everything else Abc or text.
3. Drag `reacted_at` to Columns once to confirm it reads as a date, then remove it.

## 4. Five sheets, one per README finding

**Sheet 1, Category score.** `category` to Rows, `score` to Columns as SUM, sort descending,
show labels. This is the top five table in the README.

**Sheet 2, Reaction volume.** `category` to Rows, `Number of Records` to Columns as SUM, sort
descending. Reaction count, not distinct items, so it matches the README.

**Sheet 3, Sentiment.** `sentiment` to Columns, `Number of Records` to Rows. Change the mark
type to Pie if you prefer, and add percent labels with Analysis > Percentage of Total.

**Sheet 4, Format against sentiment.** `content_type` to Rows, `Number of Records` to Columns,
`sentiment` on Colour, then Analysis > Percentage of Total > Table (across) so each content
type adds to 100 percent. This is the finding that format does not move sentiment.

**Sheet 5, Monthly volume.** `reacted_at` to Columns as a continuous MONTH(reacted_at),
`Number of Records` to Rows, line mark. Note the two partial edge months.

## 5. Assemble the dashboard

1. New Dashboard. Fixed size 1200 by 800 is a safe choice for a portfolio image.
2. Sheet 1 and Sheet 2 top row, Sheet 3 and Sheet 4 middle, Sheet 5 across the bottom.
3. Add a title: "Social media content reactions, June 2020 to June 2021".
4. Add a caption under the title: "Animals leads on reach, not intensity."
5. Optional: Dashboard > Actions > Filter, so clicking a category filters the other sheets.

## 6. Publish

1. Server > Tableau Public > Save to Tableau Public As.
2. Sign in if asked, name it "Social content reactions analysis", save.
3. The workbook opens in the browser. Copy the URL from the address bar.

## 7. Put the link in the README

At the end of `README.md`, under `## Optional: an interactive version`, add one line:

```
Interactive version: https://public.tableau.com/app/profile/yourname/viz/social-content-reactions
```

Leave the static charts where they are. They are what most people will actually look at.

## Before calling it done

- Open the link in a private browser window. It has to load without signing in.
- Every number on the dashboard matches the README.
- Axis titles say what the units are, and the date axis says the range.
- Take a screenshot of the dashboard. That screenshot is the Fiverr gig image and the image
  at the top of the GitHub repo.
