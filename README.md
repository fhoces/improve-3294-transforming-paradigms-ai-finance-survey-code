# Improvement of "Transforming Paradigms: A Global AI in Financial Services Survey" (Cambridge Centre for Alternative Finance and World Economic Forum)

Report of January 2020 (128 pages), on a survey of 151 financial firms in 2019.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the report
by the census project, that goes from the answers of the survey to the share of firms that rate the importance of AI to their business, two years
ahead, as high or very high (77 percent, Figure 3.1, printed page 40), and to the same share by type of firm (Figure 3.2) and by main sector
(Figure 3.3). **It holds code and no result.** The answers are not public, so the code has been run only on made-up files, and no result was
compared with the report. **It has never run on the authors' data.**
Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The report**: https://www.jbs.cam.ac.uk/wp-content/uploads/2020/08/2020-ccaf-ai-in-financial-services-survey.pdf, linked from
  https://www.jbs.cam.ac.uk/faculty-research/centres/alternative-finance/publications/transforming-paradigms/. The generator of made-up files
  reads the six sector names from page 21 of the PDF, so the PDF must be in `improved/inputs/` for the tests. Section 2 of the report lists the
  places searched for other materials.
- **The survey answers** (web questionnaire of the Cambridge Centre for Alternative Finance and the World Economic Forum, June to September 2019,
  151 completed responses from 33 jurisdictions): not public, and no route to access is published.

## Running

Python 3 with PyMuPDF (for the generator of made-up files only). From `improved/`, with the report PDF in `inputs/`:

    python3 test/test_all.py inputs/<report pdf>       # made-up files, 123 checks
    python3 test/plant_errors.py inputs/<report pdf>   # eight errors planted in copies of the code; a few minutes

The command for a holder of the answers is in `improved/README.md`.
