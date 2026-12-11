
"""Research Task 2: Descriptive statistics and grouped analysis
using Pandas.

Usage:
python pandas_stats.py 2024_fb_ads_president_scored_anon.csv
"""

import argparse
import csv
import gzip
import json
import math
import time
from pathlib import Path

import pandas as pd

MISSING = {'', 'n/a', 'na', 'null', 'none', 'nan'}

IDENTIFIERS = {
    'page_id',
    'ad_id',
    'illuminating_scored_message'
}

OUTPUT_FIELDS = [
    'page_id', 'ad_id', 'group_rows', 'column',
    'data_type', 'count', 'missing_count',
    'missing_percentage', 'mean', 'min', 'max',
    'median', 'std_dev_sample', 'unique',
    'mode', 'mode_frequency', 'top_5'
]


def clean(value):
    if pd.isna(value):
        return None

    value = str(value).strip()

    return None if value.lower() in MISSING else value


def parse_number(value):
    if value is None:
        return None

    try:
        number = float(
            value.replace(',', '').replace('$', '')
        )

        return number if math.isfinite(number) else None

    except (AttributeError, ValueError):
        return None


def infer_types(df):
    types = {}

    for name in df.columns:
        values = df[name].dropna()

        if values.empty:
            types[name] = 'empty'

        elif (
            name.lower() in IDENTIFIERS
            or name.lower().endswith('_id')
        ):
            types[name] = 'categorical'

        elif values.map(parse_number).notna().all():
            types[name] = 'numeric'

        else:
            types[name] = 'categorical'

    return types


def numeric_stats(series):
    numbers = series.dropna().astype(float)

    n = len(numbers)

    if n == 0:
        return {'count': 0}

    summary = numbers.describe()

    return {
        'count': n,
        'mean': float(summary['mean']),
        'min': float(summary['min']),
        'max': float(summary['max']),
        'median': float(numbers.median()),
        'std_dev_sample': (
            float(numbers.std(ddof=1))
            if n > 1 else None
        )
    }


def categorical_stats(series):
    values = series.dropna()

    counts = values.value_counts(dropna=True)

    ranked = sorted(
        (
            (str(value), int(count))
            for value, count in counts.items()
        ),
        key=lambda item: (-item[1], item[0])
    )

    top = ranked[:5]

    return {
        'count': len(values),
        'unique': int(values.nunique(dropna=True)),
        'mode': top[0][0] if top else None,
        'mode_frequency': top[0][1] if top else None,
        'top_5': json.dumps(top, ensure_ascii=False)
    }


def summarize_column(series, name, kind, total_rows):
    count = int(series.count())
    missing_count = total_rows - count

    result = {
        'column': name,
        'data_type': kind,
        'count': count,
        'missing_count': missing_count,
        'missing_percentage': (
            missing_count / total_rows * 100
            if total_rows else 0.0
        )
    }

    if kind == 'numeric':
        result.update(numeric_stats(series))

    else:
        result.update(categorical_stats(series))

    return result


def summarize_group(df, types, group_key=None):
    total_rows = len(df)

    for name in df.columns:
        result = summarize_column(
            df[name],
            name,
            types[name],
            total_rows
        )

        result['group_rows'] = total_rows

        if group_key is not None:
            result.update(group_key)

        yield result


def write_dataset_summary(df, types, output_dir):
    output_path = output_dir / 'pandas_dataset_stats.csv'

    with output_path.open(
        'w',
        encoding='utf-8',
        newline=''
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=OUTPUT_FIELDS
        )

        writer.writeheader()

        for result in summarize_group(df, types):
            writer.writerow(result)

            print(
                f"{result['column']} "
                f"({result['data_type']}) | "
                f"Count: {result['count']:,} | "
                f"Missing: {result['missing_count']:,} | "
                f"Missing %: "
                f"{result['missing_percentage']:.4f}"
            )

    print(f'\nDataset statistics saved: {output_path}')


def summarize_single_record(columns, row, types, group_key):
    """Efficiently summarize groups containing one record."""

    for name, value in zip(columns, row):
        kind = types[name]
        missing = bool(pd.isna(value))

        result = {
            'column': name,
            'data_type': kind,
            'group_rows': 1,
            'count': 0 if missing else 1,
            'missing_count': 1 if missing else 0,
            'missing_percentage': 100.0 if missing else 0.0
        }

        if kind == 'numeric':
            if not missing:
                number = float(value)

                result.update({
                    'mean': number,
                    'min': number,
                    'max': number,
                    'median': number,
                    'std_dev_sample': None
                })

        else:
            result.update({
                'unique': 0 if missing else 1,
                'mode': None if missing else str(value),
                'mode_frequency': None if missing else 1,
                'top_5': json.dumps(
                    [] if missing else [[str(value), 1]],
                    ensure_ascii=False
                )
            })

        result.update(group_key)

        yield result


def grouped_analysis(df, types, group_columns, output_dir):
    group_name = '_'.join(group_columns)

    output_path = (
        output_dir / f'pandas_by_{group_name}.csv.gz'
    )

    grouped = df.groupby(
        group_columns,
        dropna=False,
        sort=True
    )

    total_groups = grouped.ngroups

    print(f'\nGrouping by: {", ".join(group_columns)}')
    print(f'Total groups: {total_groups:,}')

    with gzip.open(
        output_path,
        'wt',
        encoding='utf-8',
        newline='',
        compresslevel=3
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=OUTPUT_FIELDS
        )

        writer.writeheader()

        # Optimize grouping when every combination is unique.
        if total_groups == len(df):

            ordered = df.sort_values(
                group_columns,
                na_position='first'
            )

            columns = list(ordered.columns)

            indexes = [
                columns.index(name)
                for name in group_columns
            ]

            for group_number, row in enumerate(
                ordered.itertuples(index=False, name=None),
                start=1
            ):

                group_key = {
                    name: (
                        None if pd.isna(row[index])
                        else row[index]
                    )
                    for name, index in zip(
                        group_columns, indexes
                    )
                }

                writer.writerows(
                    summarize_single_record(
                        columns,
                        row,
                        types,
                        group_key
                    )
                )

                if group_number % 10000 == 0:
                    print(
                        f'Processed {group_number:,} '
                        f'of {total_groups:,} groups'
                    )

        else:

            for group_number, (key, group) in enumerate(
                grouped,
                start=1
            ):

                if not isinstance(key, tuple):
                    key = (key,)

                group_key = {
                    name: None if pd.isna(value) else value
                    for name, value in zip(
                        group_columns, key
                    )
                }

                if len(group) == 1:
                    row = next(
                        group.itertuples(
                            index=False,
                            name=None
                        )
                    )

                    writer.writerows(
                        summarize_single_record(
                            list(group.columns),
                            row,
                            types,
                            group_key
                        )
                    )

                else:
                    writer.writerows(
                        summarize_group(
                            group,
                            types,
                            group_key
                        )
                    )

                if group_number % 10000 == 0:
                    print(
                        f'Processed {group_number:,} '
                        f'of {total_groups:,} groups'
                    )

    print(f'Grouped statistics saved: {output_path}')

    return total_groups


def analyze(path, output_dir):
    start_time = time.perf_counter()

    output_dir.mkdir(parents=True, exist_ok=True)

    print('Research Task 2 - Pandas')
    print(f'Pandas version: {pd.__version__}')
    print(f'Dataset: {path.name}')
    print('Loading dataset...')

    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        encoding='utf-8-sig'
    )

    required = {'page_id', 'ad_id'}

    missing_columns = required.difference(df.columns)

    if missing_columns:
        raise ValueError(
            f'Required columns missing: '
            f'{sorted(missing_columns)}'
        )

    print(f'Total rows: {len(df):,}')
    print(f'Total columns: {len(df.columns)}')

    print('\nRaw Pandas data types:')
    print(df.dtypes.to_string())

    print('\nRaw DataFrame information:')
    df.info(verbose=True, show_counts=True)

    print('\nCleaning missing values...')

    for name in df.columns:
        df[name] = df[name].map(clean)

    print('\nInferring column types...')

    types = infer_types(df)

    for name, kind in types.items():
        if kind == 'numeric':
            df[name] = df[name].map(parse_number).astype(float)

    print('\nCleaned DataFrame information:')
    df.info(verbose=True, show_counts=True)

    print('\nDATASET-LEVEL STATISTICS')

    write_dataset_summary(
        df,
        types,
        output_dir
    )

    print('\nGROUPED ANALYSIS')

    page_groups = grouped_analysis(
        df,
        types,
        ['page_id'],
        output_dir
    )

    page_ad_groups = grouped_analysis(
        df,
        types,
        ['page_id', 'ad_id'],
        output_dir
    )

    elapsed_time = time.perf_counter() - start_time

    summary = {
        'dataset': path.name,
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'page_id_groups': page_groups,
        'page_id_ad_id_groups': page_ad_groups,
        'inferred_types': types,
        'pandas_version': pd.__version__,
        'execution_time_seconds': round(elapsed_time, 2)
    }

    summary_path = output_dir / 'pandas_summary.json'

    with summary_path.open(
        'w',
        encoding='utf-8'
    ) as handle:

        json.dump(summary, handle, indent=4)

    print('\nANALYSIS COMPLETE')
    print(f'Total rows: {len(df):,}')
    print(f'Total columns: {len(df.columns)}')
    print(f'Page groups: {page_groups:,}')
    print(f'Page/ad groups: {page_ad_groups:,}')
    print(f'Execution time: {elapsed_time:.2f} seconds')
    print(f'All results saved in: {output_dir}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        'csv_file',
        type=Path,
        help='Path to professor-provided CSV'
    )

    parser.add_argument(
        '--output-dir',
        type=Path,
        default=Path('results'),
        help='Directory for generated statistics'
    )

    args = parser.parse_args()

    if not args.csv_file.is_file():
        parser.error(f'File not found: {args.csv_file}')

    analyze(args.csv_file, args.output_dir)


if __name__ == '__main__':
    main()
