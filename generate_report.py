import argparse
import re

import pyreadstat
import pandas as pd

from report_logic import (
    build_summary,
    check_monthly_data,
)


def parse_wave_month(value):
    if not re.fullmatch(r"[0-9]{6}", value):
        raise argparse.ArgumentTypeError(
            "must be a valid month in YYYYMM format, for example 202610"
        )

    year = int(value[:4])
    month = int(value[4:6])
    if year < 1 or month < 1 or month > 12:
        raise argparse.ArgumentTypeError(
            "must be a valid month in YYYYMM format, for example 202610"
        )
    return int(value)


parser = argparse.ArgumentParser()
parser.add_argument(
    "current_wave_month",
    type=parse_wave_month,
    help="Current wave month in YYYYMM format, for example 202610",
)
parser.add_argument(
    "filename",
    nargs="?",
    default=r"./data/Corvale Consumer Pulse Oct26.sav",
    help="Path to the input SAV file",
)
args = parser.parse_args()

df, metadata = pyreadstat.read_sav(
    args.filename
)

data_dictionary = pd.read_csv(
    r"./inputs/data_dictionary.csv"
)

current_wave_month = args.current_wave_month
report_current_month = build_summary(df, current_wave_month, data_dictionary)

# Export as a CSV file, with the current_wave_month included in the filename
report_current_month.to_csv(f"data/report_{current_wave_month}.csv", index=False)

print(f"Report for wave month {current_wave_month} has been generated and saved as data/report_{current_wave_month}.csv")

check_monthly_data(df, data_dictionary, current_wave_month)


