# Build the Power BI report

Allow about two hours. You need Power BI Desktop (free, Windows). Everything to paste is in this folder.

## 1. Load the data

1. Open Power BI Desktop and choose **Blank report**.
2. **Home > Transform data**. In the editor, choose **New Source > Blank Query**, then **Advanced Editor**.
3. From `queries.pq`, paste Query 1 (from `let` to `Typed`). Rename the query to **Survey**.
4. Repeat with Query 2 and name it **Satisfaction**.
5. If asked about access, choose **Anonymous**. If asked about privacy levels, choose **Public**.
6. **Close & Apply**. Survey has 630 rows. Satisfaction has 3,722, because unanswered scores are dropped.

The data comes from GitHub, so Refresh works on any computer. The original report pointed to a file on one desktop.

## 2. Set up the model

1. In **Model view**, drag `Survey[response_id]` onto `Satisfaction[response_id]`. It should be **one to many**, with a **single** filter direction from Survey to Satisfaction.
2. Turn off **File > Options > Data Load > Auto date/time** for this file.
3. In **Table view**, select each column on the left, then **Column tools > Sort by column**:

| Column | Sort by |
|---|---|
| pay_band | pay_band_order |
| difficulty | difficulty_order |
| age_group | age_group_order |
| pay_happiness | pay_happiness_order |

4. Add every measure in `measures.dax` with **Modeling > New measure**.
5. Format Average pay, Pay low and Pay high as currency with no decimals. Format the four `%` measures and *Pay compared with US* as percentages.
6. **View > Themes > Browse for themes** and choose `theme.json`.

**Check now:** put measures on cards and compare them with `EXPECTED_VALUES.md`. It's much easier to find a mistake here than after the pages are built.

## 3. Page 1: Pay

Title: **Where you live shapes data pay far more than your job title**

| Visual | Fields | Settings |
|---|---|---|
| 3 cards across the top | Working people, Average pay, Middle pay range | |
| Bar chart, left | Y: country_group. X: Average pay | Sort by pay, data labels on |
| 100% stacked bar, right | Y: country_group. X: Working people. Legend: pay_band | Light to dark blue, from lowest to highest pay |
| Bar chart, bottom | Y: role. X: Average pay. Tooltips: Working people | Visual filter: country_group is United States. In the Analytics pane, turn on **Error bars** with Pay low and Pay high |
| Slicers | role, education | Dropdown style |

Under **Format > Edit interactions**, stop the country charts from filtering the US role chart.

## 4. Page 2: Getting in

Title: **Switching careers is harder at the start, with no sign of lower pay later**

| Visual | Fields | Settings |
|---|---|---|
| 2 cards | Switched career %, Found it hard % | |
| 100% stacked bar | Y: switched_career. X: People. Legend: difficulty | Blue for easy, grey for neither, red for difficult |
| Clustered bar | Y: country_group. X: Average pay. Legend: switched_career | Shows the comparison within each country. Canada's non-switchers are blank because only 8 answered |
| Bar chart | Y: education. X: Found it hard % | Add People to the tooltip |
| Slicers | country_group, age_group | |

## 5. Page 3: Satisfaction

Title: **Pay is the biggest complaint, but not the only thing people want**

| Visual | Fields | Settings |
|---|---|---|
| Bar chart, left | Y: Satisfaction[topic]. X: Average score | Sort ascending, axis from 0 to 10 |
| 100% stacked bar, right | Y: pay_happiness. X: Working people. Legend: top_priority | Filter out blanks in pay_happiness |
| Line chart, bottom | X: pay_band. Y: Average score. Legend: Satisfaction[topic] | Visual filter: Working people is 10 or more |
| Slicers | country_group, role | |

## 6. Finish

- On every page, add a card with **Selection note**, and a text box: *Survey by Alex Freberg (Alex The Analyst), June 2022. People chose pay ranges, so averages are estimates. Not adjusted for cost of living.*
- **View > Sync slicers** keeps the country and role choices the same across pages.
- Give each visual alt text under **Format > General**.
- Set up **View > Mobile layout** for page 1.
- Save as `powerbi/data_careers.pbix`, take a screenshot of each page, and add them to the README.

## Questions to be ready for in an interview

- **Why hide averages under 10 people?** The US has one data architect in this survey. One salary isn't an average.
- **Why show the middle pay range as well?** People chose ranges, so an average rests on an assumption about where in the range they sit. The middle range doesn't.
- **Why `KEEPFILTERS`?** Without it, the condition in `CALCULATE` replaces the reader's slicer choice on that column instead of adding to it.
- **Why a separate Satisfaction table?** Six score columns would need six measures. One long table lets a single measure and chart compare them all.
- **How did you repair the dates?** The export swapped day and month and lost every date after the 12th. Each response ID starts with its creation time, which gave the real dates back.
- **What would you do with more data?** Ask for exact pay and years of experience, and adjust for the cost of living.
