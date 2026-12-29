"""Research Task 2: Descriptive statistics and grouped analysis using Polars."""

import argparse
import csv
import gzip
import json
import math
import time
from pathlib import Path

import polars as pl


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


def parse_number(value):
    if value is None:
        return None

    try:
        number = float(
            value.replace(',', '').replace('$', '')
        )

        return number if math.isfinite(number) else None

    except (ValueError, AttributeError):
        return None


def load_dataset(path):
    df = pl.read_csv(
        path,
        infer_schema=False,
        encoding='utf8'
    )

    expressions = []

    for name in df.columns:
        cleaned = pl.col(name).str.strip_chars()

        expressions.append(
            pl.when(
                cleaned.str.to_lowercase().is_in(sorted(MISSING))
            )
            .then(None)
            .otherwise(cleaned)
            .alias(name)
        )

    return df.with_columns(expressions)


def infer_types(df):
    types = {}
    converted_columns = []

    for name in df.columns:
        values = df[name].drop_nulls()

        if len(values) == 0:
            types[name] = 'empty'

        elif (
            name.lower() in IDENTIFIERS
            or name.lower().endswith('_id')
        ):
            types[name] = 'categorical'

        elif parse_number(values[0]) is None:
            types[name] = 'categorical'

        else:
            numbers = df[name].map_elements(
                parse_number,
                return_dtype=pl.Float64
            )

            if numbers.null_count() == df[name].null_count():
                types[name] = 'numeric'
                converted_columns.append(numbers.alias(name))
            else:
                types[name] = 'categorical'

    if converted_columns:
        df = df.with_columns(converted_columns)

    return df, types


def numeric_stats(values):
    if len(values) == 0:
        return {}

    return {
        'mean': values.mean(),
        'min': values.min(),
        'max': values.max(),
        'median': values.median(),
        'std_dev_sample': (
            values.std(ddof=1)
            if len(values) > 1 else None
        )
    }


def categorical_stats(values):
    counts = values.value_counts()

    ranked = sorted(
        counts.iter_rows(),
        key=lambda pair: (-pair[1], pair[0])
    )[:5]

    return {
        'unique': values.n_unique(),
        'mode': ranked[0][0] if ranked else None,
        'mode_frequency': ranked[0][1] if ranked else None,
        'top_5': json.dumps(ranked, ensure_ascii=False)
    }


def summarize_group(df, types, group_key=None):
    total_rows = df.height

    for name in df.columns:
        values = df[name].drop_nulls()
        missing_count = total_rows - len(values)

        result = {
            'column': name,
            'data_type': types[name],
            'group_rows': total_rows,
            'count': len(values),
            'missing_count': missing_count,
            'missing_percentage': (
                missing_count / total_rows * 100
                if total_rows else 0.0
            )
        }

        if types[name] == 'numeric':
            result.update(numeric_stats(values))
        else:
            result.update(categorical_stats(values))

        if group_key is not None:
            result.update(group_key)

        yield result


def summarize_single_record(columns, row, types, group_key):

    for name, value in zip(columns, row):

        missing = value is None

        result = {
            'column': name,
            'data_type': types[name],
            'group_rows': 1,
            'count': 0 if missing else 1,
            'missing_count': 1 if missing else 0,
            'missing_percentage': 100.0 if missing else 0.0
        }

        if types[name] == 'numeric':

            if not missing:
                result.update({
                    'mean': value,
                    'min': value,
                    'max': value,
                    'median': value,
                    'std_dev_sample': None
                })

        else:

            result.update({
                'unique': 0 if missing else 1,
                'mode': None if missing else value,
                'mode_frequency': None if missing else 1,
                'top_5': json.dumps(
                    [] if missing else [[value, 1]],
                    ensure_ascii=False
                )
            })

        result.update(group_key)

        yield result


def write_dataset_summary(df, types, output_dir):

    output_path = output_dir / 'polars_dataset_stats.csv'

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


def grouped_analysis(df, types, group_columns, output_dir):

    group_name = '_'.join(group_columns)

    output_path = (
        output_dir / f'polars_by_{group_name}.csv.gz'
    )

    group_sizes = df.group_by(group_columns).agg(
        pl.len().alias('_group_rows')
    )

    total_groups = group_sizes.height

    print(f'\nGrouping by: {", ".join(group_columns)}')
    print(f'Total groups: {total_groups:,}')

    ordered_df = df.sort(
        group_columns,
        nulls_last=False
    )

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

        # Optimize cases where every group has one record.
        if total_groups == df.height:

            indexes = [
                df.columns.index(name)
                for name in group_columns
            ]

            for group_number, row in enumerate(
                ordered_df.iter_rows(),
                start=1
            ):

                group_key = {
                    name: row[index]
                    for name, index in zip(
                        group_columns,
                        indexes
                    )
                }

                writer.writerows(
                    summarize_single_record(
                        df.columns,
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

            groups = ordered_df.group_by(
                group_columns,
                maintain_order=True
            )

            for group_number, (key, group) in enumerate(
                groups,
                start=1
            ):

                if not isinstance(key, tuple):
                    key = (key,)

                group_key = dict(
                    zip(group_columns, key)
                )

                writer.writerows(
                    summarize_group(
                        group,
                        types,
                        group_key
                    )
                )

                if group_number % 1000 == 0:
                    print(
                        f'Processed {group_number:,} '
                        f'of {total_groups:,} groups'
                    )

    print(f'Grouped statistics saved: {output_path}')

    return total_groups


def analyze(path, output_dir):

    start_time = time.perf_counter()

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    print('Research Task 2 - Polars')
    print(f'Polars version: {pl.__version__}')
    print(f'Dataset: {path.name}')
    print('Loading dataset...')

    df = load_dataset(path)

    required = {'page_id', 'ad_id'}

    missing_columns = required.difference(df.columns)

    if missing_columns:
        raise ValueError(
            f'Required columns missing: {sorted(missing_columns)}'
        )

    print(f'Total rows: {df.height:,}')
    print(f'Total columns: {df.width}')

    print('\nInferring column types...')

    df, types = infer_types(df)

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
        'total_rows': df.height,
        'total_columns': df.width,
        'page_id_groups': page_groups,
        'page_id_ad_id_groups': page_ad_groups,
        'inferred_types': types,
        'polars_version': pl.__version__,
        'execution_time_seconds': round(elapsed_time, 2)
    }

    summary_path = output_dir / 'polars_summary.json'

    with summary_path.open(
        'w',
        encoding='utf-8'
    ) as handle:

        json.dump(summary, handle, indent=4)

    print('\nANALYSIS COMPLETE')
    print(f'Total rows: {df.height:,}')
    print(f'Total columns: {df.width}')
    print(f'Page groups: {page_groups:,}')
    print(f'Page/ad groups: {page_ad_groups:,}')
    print(f'Execution time: {elapsed_time:.2f} seconds')
    print(f'All results saved in: {output_dir}')


def main():

    parser = argparse.ArgumentParser(
        description=__doc__
    )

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
        parser.error(
            f'File not found: {args.csv_file}'
        )

    analyze(
        args.csv_file,
        args.output_dir
    )


if __name__ == '__main__':
    main()