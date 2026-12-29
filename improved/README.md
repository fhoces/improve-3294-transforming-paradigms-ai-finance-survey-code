# Code for the share of financial firms that rate AI of high or very high importance in two years, written from the report

The study is "Transforming Paradigms: A Global AI in Financial Services Survey" (Cambridge Centre for Alternative Finance and World Economic
Forum, 2020). The code goes from a respondent export of the survey to the shares of Figures 3.1 to 3.3 of the report: over all firms, by type of
firm and by main sector. **It has never been run on the authors' data. It has no result.** What was done and checked:
[the report](../IMPROVEMENT-REPORT.md).

## The chain
`code/run_all.py`: completed responses (page 21); one row per firm, with a stop when a firm repeats (a switch keeps the first or the last row);
the two items of the question, "currently" and "in two years", as two columns named in the settings (the wording is not printed); the top two
of the six answers of Figure 3.1, "very high" and "high"; the firms that answered the item as the base; no weights. It writes the six-point
distribution of both items, the shares by type of firm and by main sector, and a table by headquarters region that the report does not print.
Each step is counted. An answer code that no setting names stops the run.

`code/settings.json` holds every setting; `out/choices.tsv` gives each one its place in the report.

## How to run it on the answers

    python3 code/run_all.py <folder with survey_export.csv> [<output folder>]
    python3 test/compare_printed.py <output folder>

Set the column names and answer codes of the export in `code/settings.json` first. The second command compares the outputs with the shares
the report prints (`test/printed.tsv`) by the census match rule.

## The tests, on made-up files

    python3 test/test_all.py inputs/<report pdf>
    python3 test/plant_errors.py inputs/<report pdf>

The made-up files are written into a temporary folder. Their firms and answers are invented and say nothing about the study.
