# README

## How to run

First, install the python packages:

```bash
pip install -r requirements.txt
```

To generate a summary file for a particular month in csv format, run *generate_report.py*

```bash
python generate_report.py <Month in YYYYMM format> <Optional .sav file path>
```

To run the Streamlit app, run *app.py*
```bash
python -m streamlit run app.py
```

## How I would run this automatically

Depending on the tools and platform that the team has, I would set up a cronjob, to have it run on 2nd or 3rd of every month, or whenever the data from last month is guaranteed to have been uploaded.

The input .sav file name should also be fixed, to avoid having to change the filename in the script every time it runs.


And if there's an error (e.g. the script fails because of a data check), there should be an alert system, either via email or Teams chat, to notify team members that there's a problem with this run data.

And if the script runs successfully, the script should send an email to the data analyst, for final review and formatting, before sending it to the manager for review.


## Report for October 2026 data

The report is generated as a csv file *report_202610.csv*, in the *data* folder

## Output of the check for October 2026 data

```bash
ValueError: Monthly data checks failed:
- main_bank has codes not in the dictionary {14.0: 51}: 51 row(s); sample row indexes: [6750, 6761, 6768, 6777, 6780, 6822, 6825, 6836, 6842, 6845].
- Duplicate resp_id: 80 row(s); sample row indexes: [6756, 6767, 6782, 6784, 6791, 6806, 6827, 6839, 6872, 6885].
Check the source data and dictionary before reporting.
```

## Reply to the account manager

Reply to Sam
Subject: October tracker and September figures

Hi Sam,

Please hold the October tracker for now. We found two data issues and an error in the way the NPS figures were calculated.

The October file contains 40 duplicate interviews, apparently caused by the supplier’s resend. Kestrel’s missing figures appear to be due to its name change: it was recorded under a new code that the report did not recognise. We’ll confirm both with the supplier.

We also found that “Don’t know” answers were incorrectly counted against NPS. This affected September’s report as well as the October draft, so the September NPS figures should not be relied on without correction.

Our provisional recalculation puts Corvale at 21.1 in September and 18.8 in October, a fall of 2.3 points, rather than the apparent 8.5-point fall. We cannot yet say why the score changed.

For Thursday, I suggest telling the client that we identified reporting and data issues, are confirming the source data, and will provide corrected figures once those checks are complete.

Thanks,
Reporting team

## Technical note for the team

October 2026 investigation

- Duplicates: The October file has 490 rows and 450 unique respondent IDs. Forty IDs appear twice; each pair is identical across all supplied fields and dated 14 or 15 October. The supplier notes describe a resend of those interviews. Provisional calculations remove one row per pair; obtain supplier confirmation.

- Kestrel: SPSS labels code 14 as “Kestrel Bank”; the dictionary lists code 4 as “Kestrel Mutual.” Fieldwork notes confirm the name change. October has 51 code-14 rows, or 49 after deduplication. Confirm that codes 4 and 14 represent the same reporting brand before combining them.

- NPS: The September workbook and October draft figures can be reproduced by treating code 99 (“Don’t know”) as a detractor. This also reproduces all 78 September trend cells. The specification instead excludes those answers from the NPS base. Recalculated Corvale NPS is 21.1 for September and, after provisional deduplication, 18.8 for October.

- Build: The current script exports a CSV before running checks. Its month-on-month calculation also needs review. The existing October CSV should not be used for reporting.