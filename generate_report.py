import argparse
import re

import pyreadstat
import pandas as pd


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

def generate_report(df, wave_month, data_dictionary):

    df_current = df[df["wave_month"] == wave_month]

    main_bank_rows = data_dictionary.loc[
        data_dictionary["variable"] == "main_bank"
    ]

    main_bank_map = main_bank_rows.set_index("code")["code_label"].to_dict()

    result_df = df_current[df_current["nps_rec"].between(0, 10)].groupby("main_bank").size().reset_index(name="count").sort_values(by="count", ascending=False)
    result_df["main_bank_label"] = result_df["main_bank"].map(main_bank_map)

    total_count = result_df["count"].sum()
    total_row = pd.DataFrame({"main_bank": ["Total"], "count": [total_count], "main_bank_label": ["Total"]})
    result_df = pd.concat([result_df, total_row], ignore_index=True)

    result_df["Promoters"] = (result_df["main_bank"].apply(lambda x: df_current[(df_current["main_bank"] == x) & (df_current["nps_rec"].isin([9, 10]))].shape[0]) * df_current["weight"].mean()) / result_df["count"] * 100
    result_df["Promoters"] = result_df["Promoters"].round(1)

    valid_nps = df_current.loc[df_current["nps_rec"].between(0, 10)]

    category_weights = {
        "Promoters": valid_nps.loc[valid_nps["nps_rec"].isin([9, 10])]
            .groupby("main_bank")["weight"].sum(),
        "Passives": valid_nps.loc[valid_nps["nps_rec"].isin([7, 8])]
            .groupby("main_bank")["weight"].sum(),
        "Detractors": valid_nps.loc[valid_nps["nps_rec"].between(0, 6)]
            .groupby("main_bank")["weight"].sum(),
    }

    valid_weight = valid_nps.groupby("main_bank")["weight"].sum()
    denominator = result_df["main_bank"].map(valid_weight)

    for column, weights in category_weights.items():
        numerator = result_df["main_bank"].map(weights).fillna(0)
        result_df[column] = (
            numerator.div(denominator.where(denominator.ne(0))) * 100
        ).round(1)

    total_promoters = valid_nps.loc[valid_nps["nps_rec"].isin([9, 10])]["weight"].sum()
    total_passives = valid_nps.loc[valid_nps["nps_rec"].isin([7, 8])]["weight"].sum()
    total_detractors = valid_nps.loc[valid_nps["nps_rec"].between(0, 6)]["weight"].sum()

    total_count = valid_nps["weight"].sum()

    result_df.loc[result_df["main_bank"] == "Total", "Promoters"] = round((total_promoters / total_count) * 100, 1)
    result_df.loc[result_df["main_bank"] == "Total", "Passives"] = round((total_passives / total_count) * 100, 1)
    result_df.loc[result_df["main_bank"] == "Total", "Detractors"] = round((total_detractors / total_count) * 100, 1)

    result_df["NPS"] = (
        result_df["Promoters"] - result_df["Detractors"]
    ).round(1)

    is_total = result_df["main_bank"].eq("Total")
    valid_sat = df_current.loc[df_current["sat_overall"].between(1, 5)]
    sat_weight_by_bank = valid_sat.groupby("main_bank")["weight"].sum()
    satisfied_weight_by_bank = (
        valid_sat.loc[valid_sat["sat_overall"].isin([4, 5])]
        .groupby("main_bank")["weight"]
        .sum()
    )

    sat_denominator = result_df["main_bank"].map(sat_weight_by_bank)
    sat_numerator = result_df["main_bank"].map(satisfied_weight_by_bank).fillna(0)

    result_df["Satisfied"] = (
        sat_numerator.div(sat_denominator.where(sat_denominator.ne(0))) * 100
    ).round(1)

    total_sat_weight = valid_sat["weight"].sum()
    if total_sat_weight != 0:
        total_satisfied_weight = valid_sat.loc[
            valid_sat["sat_overall"].isin([4, 5]), "weight"
        ].sum()
        result_df.loc[is_total, "Satisfied"] = round(
            total_satisfied_weight / total_sat_weight * 100,
            1,
        )

    result_df["Change vs previous month"] = ""

    result_df = result_df[
        [   
            "main_bank",
            "main_bank_label",
            "count",
            "Promoters",
            "Passives",
            "Detractors",
            "NPS",
            "Change vs previous month",
            "Satisfied"
        ]
    ]

    result_df.rename(
        columns={
            "main_bank_label": "Brand",
            "count": "Base",
            "Promoters": "Promoters %",
            "Passives": "Passives %",
            "Detractors": "Detractors %",
            "NPS": "NPS",
            "Change vs previous month": "Change vs previous month",
            "Satisfied": "Satisfied %"
        },
        inplace=True
    )

    return result_df
    

def calculate_change_vs_previous_month(report_current_month, report_previous_month):
    report_current_month = report_current_month.copy()
    report_previous_month = report_previous_month.copy()

    # Change vs previous month | This month's NPS minus the previous month's NPS, both calculated the same way. Group by main_bank
    if "NPS" in report_current_month.columns and "NPS" in report_previous_month.columns:
        report_current_month["Change vs previous month"] = (
            report_current_month.groupby("main_bank")["NPS"].transform("mean") -
            report_previous_month.groupby("main_bank")["NPS"].transform("mean")
        ).round(1)


    return report_current_month
    
        

current_wave_month = args.current_wave_month
previous_wave_month = current_wave_month - 1 if current_wave_month % 100 != 1 else current_wave_month - 89
report_current_month = generate_report(df, current_wave_month, data_dictionary)
report_previous_month = generate_report(df, previous_wave_month, data_dictionary)
report_current_month = calculate_change_vs_previous_month(report_current_month, report_previous_month)


# Remove Other and NaN () rows from the result_df
report_current_month = report_current_month[~report_current_month["Brand"].isin(["Other", float("nan")])]

# Rename the "Total" row to "Total market"
report_current_month.loc[report_current_month["Brand"] == "Total", "Brand"] = "Total market"

## Just a note, Kestrel Mutual was changed to Kestrel Bank. This needs to be updated in data_dictionary.csv for the upcoming month. For now, changing it manually in the result_df.
report_current_month.loc[report_current_month["Brand"] == "Kestrel Mutual", "Brand"] = "Kestrel Bank"

# Drop main_bank column
report_current_month = report_current_month.drop(columns=["main_bank"], errors="ignore")

# Export as a CSV file, with the current_wave_month included in the filename
report_current_month.to_csv(f"data/report_{current_wave_month}.csv", index=False)

print(f"Report for wave month {current_wave_month} has been generated and saved as data/report_{current_wave_month}.csv")

    
def check_monthly_data(df, dictionary, expected_month):
    """Check a month's data and raise an error listing any problems.

    """

    monthly_data = df[df['wave_month'] == expected_month]

    errors = []
    required = dictionary['variable'].dropna().unique()
    missing = sorted(set(required) - set(monthly_data.columns))
    if missing:
        errors.append(f"Missing columns: {', '.join(missing)}.")
    duplicate_columns = monthly_data.columns[monthly_data.columns.duplicated(keep=False)].unique().tolist()
    if duplicate_columns:
        errors.append(f'Duplicate column names found: {duplicate_columns}; checks for these columns were skipped.')
    usable_columns = set(monthly_data.columns) - set(duplicate_columns)
    if monthly_data.empty:
        errors.append(f'No data found for month {expected_month}.')

    def report_rows(message, mask):
        if mask.any():
            rows = monthly_data.index[mask].tolist()[:10]
            errors.append(f'{message}: {int(mask.sum())} row(s); sample row indexes: {rows}.')

    for column in required:
        if column in usable_columns and column not in ('nps_rec', 'sat_overall'):
            report_rows(f'{column} is missing', monthly_data[column].isna())

    for column, definitions in dictionary.groupby('variable'):
        if column not in usable_columns:
            continue
        codes = definitions['code'].dropna()
        if not codes.empty:
            values = monthly_data[column]
            invalid = values.notna() & ~values.isin(codes)
            if invalid.any():
                examples = values[invalid].value_counts().head(10).to_dict()
                report_rows(f'{column} has codes not in the dictionary {examples}', invalid)

    if 'resp_id' in usable_columns:
        ids = pd.to_numeric(monthly_data['resp_id'], errors='coerce')
        invalid = monthly_data['resp_id'].notna() & (ids.isna() | (ids.abs() == float('inf')))
        report_rows('resp_id is not a finite number', invalid)
        report_rows('Duplicate resp_id', ids.notna() & ids.duplicated(keep=False))

    if 'wave_month' in usable_columns:
        month_text = str(expected_month)
        if len(month_text) != 6 or not month_text.isdigit() or pd.isna(pd.to_datetime(month_text, format='%Y%m', errors='coerce')):
            errors.append(f'Invalid expected month {expected_month!r}; use YYYYMM.')
        else:
            months = pd.to_numeric(monthly_data['wave_month'], errors='coerce')
            report_rows(f'wave_month does not match {expected_month}', months.notna() & months.ne(int(month_text)))
            report_rows('wave_month is not numeric', monthly_data['wave_month'].notna() & months.isna())

    if 'int_date' in usable_columns:
        dates = pd.to_datetime(monthly_data['int_date'], errors='coerce')
        report_rows('int_date is not a valid date', monthly_data['int_date'].notna() & dates.isna())

    if 'weight' in usable_columns:
        weights = pd.to_numeric(monthly_data['weight'], errors='coerce')
        invalid = monthly_data['weight'].notna() & (weights.isna() | (weights <= 0) | (weights == float('inf')))
        report_rows('weight must be a positive finite number', invalid)

    if errors:
        raise ValueError('Monthly data checks failed:\n- ' + '\n- '.join(errors) + '\nCheck the source data and dictionary before reporting.')
    print(f'Monthly data checks passed for {expected_month} ({len(monthly_data)} rows).')

check_monthly_data(df, data_dictionary, current_wave_month)


