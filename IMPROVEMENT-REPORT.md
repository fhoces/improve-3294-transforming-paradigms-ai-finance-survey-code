# Improvement report: code from the report for the share of financial firms that expect AI to be of high importance within two years

| | |
|---|---|
| Study | Transforming Paradigms: A Global AI in Financial Services Survey |
| Authors | Ryll, Barton, Zhang, McWaters, Schizas, Hao, Bear, Preziuso, Sege, Wardrop, Rau, Debata, Rowan, Adams, Gray and Yerolemou (Cambridge Centre for Alternative Finance and World Economic Forum), 2020 |
| Version used | Final report, January 2020 (128 pages), https://www.jbs.cam.ac.uk/wp-content/uploads/2020/08/2020-ccaf-ai-in-financial-services-survey.pdf, linked from https://www.jbs.cam.ac.uk/faculty-research/centres/alternative-finance/publications/transforming-paradigms/ |
| Census score before | 3 of 7: method described in detail: how the survey was made and how the main share is counted; no answers, result files or code published |
| Census score after | 4 of 7: code of ours, written from the report, runs from a survey export to the main share and its printed breakdowns; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.96 dollars at API list prices: 2.20 for the searches, the code and its checks and 1.76 for the second check and this repository |

## 1. Summary
The report finds that 77 percent of the 151 financial firms surveyed in 2019 rated the importance of AI to their business, two years ahead, as high or very high, but the authors published neither the answers nor any code. This improvement adds Python code, written from the report's description of the survey, that takes a respondent export to that share, to the share today, and to the shares by type of firm and by sector that the report prints. The code has run only on made-up files shaped like the survey, so the new score says that the counting step is now written down and tested, not that the number was reproduced.

## 2. What the authors published
The report only. The Cambridge publication page links the report PDF and nothing else. The report describes the survey (printed page 21): a web questionnaire of 55 questions, nine of them compulsory, sent in June 2019 and open four months, aimed at senior managers of financial firms, with 151 completed responses from 33 jurisdictions and the mix of firms by type, sector and region. It prints the answers to the question on the importance of AI as shares in Figures 3.1, 3.2 and 3.3 (pages 40 to 42). It does not print the wording of the question, the number of firms invited, or the number that answered this question.
Searched on 29 December 2026: GitHub repositories (two queries): nothing. DataCite (covers Harvard Dataverse, openICPSR, Zenodo, Dryad, Mendeley Data and figshare) by title, authors and DOI: nothing. The Cambridge publication page: the report PDF only. Zenodo by title: nothing for this survey. OpenAlex: the work and a copy on a preprint server, with no data link. Searched on 24 and 25 December 2026 for the census score: the Centre's data pages, the pages of several authors, a later survey by the same Centre (2026, a new sample), arXiv, Hugging Face and web searches: nothing. Not searched, because the pages refuse automated access or were down: OSF, Harvard Dataverse's own search, the World Economic Forum's report and press pages, and a university repository record of the report.

## 3. What was improved
`improved/code/run_all.py` takes a survey export (one CSV, one row per response) to the shares the report prints. It keeps completed responses (page 21), checks that each firm appears once (page 21 and page 5 give 151 responses and 151 firms), takes the two items of the question ("currently" and "in two years") as two columns named in the settings, counts "very high" and "high", the top two of the six answers in the legend of Figure 3.1, and divides by the firms that answered the item. It writes the six-point distribution of both items (Figure 3.1), the shares by type of firm, FinTech and Incumbent (Figure 3.2), the shares by main sector, with the four sectors of Figure 3.3 marked and the two smaller ones computed too, and a table by headquarters region that the report does not print, marked as such.
The wording of the question is the authors' and is not printed, so the code takes the column names as settings. `improved/code/settings.json` holds every open choice. `improved/test/` holds a generator of made-up exports, the tests, the planted errors, and a script that compares an output folder with the printed values, for a holder of the answers.

## 4. How it was checked
- The generator writes a made-up export of the size and layout the report describes: 151 completed firms split by type, sector and region in the proportions of page 21, 14 partial responses, blanks in both items (the question was not compulsory), and in two variants three firms that answered twice and a "don't know" code. The answers are random, not the report's values. The generator records the true shares by its own path, without reading the export.
- 123 checks: the counts at each step, the main share, the share today, the six-point distributions, the shares by type, sector and region, five switches (blanks in the base, weights, the sum of rounded shares, keep first or last of a repeated firm, "don't know" dropped or counted), and three stops (a missing column, repeated firms, a code off the scale). All pass.
- 8 planted errors, each in a copy of the code (moderate counted as high, blanks kept in the base, partial responses kept, the "currently" item used for two years, groups by type taken from the region column, weights ignored when switched on, repeated firms passed in silence, the overall share as a plain mean of the two types): all 8 make the tests fail.
- A run from a clean copy in a new folder gives byte-identical files.
- A diagnostic, not a check: the six rounded shares of each bar of Figure 3.1 allow almost any base from 114 to 151 firms, so they do not tell how many firms answered.
- A second check by a new agent, who wrote its own count from the report before reading this code: on the made-up export of seed 1 it gives the same shares to four decimals (84 of 144 answering firms, 58.3333 percent in two years; FinTech 51.9481, Incumbent 65.6716; the six sectors equal). It found that the report supports the top two of six answers (36 plus 41 in Figure 3.1 is the printed 77), one row per firm (page 21 and page 5) and no weights. Two more errors planted by the checker (a firm counted only if it answered both items; a group's share taken over the whole sample) make 88 and 44 checks fail. No error was found in the code.

## 5. What it does not do
It does not compute 77 percent: the answers are not public. It does not show that the authors' file has this layout, these codes or one row per firm. It does not recover the wording of the question or the number of firms that answered it. It does not cover the other numbers of the report (the use of AI in five business areas, the job changes by 2030, the risks and hurdles).

## 6. Choices the paper does not state
- The two items of the question: two columns named in the settings (the wording is not printed).
- Answer codes: 1 to 6 for very high to none; "high or very high" = codes 1 and 2.
- Completed responses: a status code (page 21 counts completed responses only).
- One row per firm: the run stops if a firm repeats (switch: keep the first or the last row).
- Base: firms that answered the item (switch: all completed firms, blanks counted as not high). Figure 3.1 shows no "no answer" bar.
- "Don't know": none expected; if present, dropped (switch: counted as not high).
- Weights: none, as no weight is stated (switch: a weight column).
- Main share: the pooled share of the top two answers, not the sum of two rounded shares (switch, for diagnostics).
Details, with the place in the report: `improved/out/choices.tsv`.

## 7. How to get the data
The answers of the 2019 survey are held by the Cambridge Centre for Alternative Finance. No route to access is published. The report is public on the Centre's site. The repository holds no data.

## 8. How to run it
Python 3.11; the standard library for the main code; PyMuPDF 1.27 for the generator of made-up files (it reads the six sector names from page 21 of the report). From the folder `improved/`, with the report PDF in `inputs/` (and, for a holder of the answers, the export there too, with its column names and codes set in `code/settings.json`):
- `python3 code/run_all.py inputs [<output folder>]`.
- The tests: `python3 test/test_all.py inputs/<report pdf>` (123 checks) and `python3 test/plant_errors.py inputs/<report pdf>` (8 planted errors; under a minute).
- For a holder of the answers: `python3 test/compare_printed.py <output folder>` compares the outputs with the printed shares by the census match rule.
- A made-up export: `python3 test/make_fake.py inputs/<report pdf> <folder> 1` (seed 1 gives the export behind the outputs in `out/fake-base/`).

## 9. Files
- `improved/code/`: `run_all.py` and `settings.json` (every open choice).
- `improved/test/`: `make_fake.py`, `test_all.py`, `plant_errors.py`, `compare_printed.py`, `printed.tsv` (the shares printed in Figures 3.1 to 3.3, with their places).
- `improved/out/`: `checks.txt`, `planted.txt`, `choices.tsv`, `diagnostic-base.txt`, `checks-summary.txt`, and `fake-base/` (the generator's true shares for the made-up export of seed 1 and our outputs on it; the export itself is not kept, `test/make_fake.py` writes it again).
- `improved/inputs/SOURCES.tsv`: the report (public) and the answers (not public).
- `README.md` and `improved/README.md`: where to get the report, and how to run the code and the tests.
