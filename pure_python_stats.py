
"""Research Task 2: Descriptive statistics and grouped analysis
using Python's standard library only.

Usage:
python pure_python_stats.py 2024_fb_ads_president_scored_anon.csv
"""

import argparse
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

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


def is_missing(value):
    return value is None or value.strip().lower() in MISSING


def clean_value(value):
    return None if is_missing(value) else value.strip()


def as_number(value):
    if value is None:
        return None

    try:
        number = float(value.replace(',', '').replace('$', ''))
        return number if math.isfinite(number) else None
    except (AttributeError, ValueError):
        return None


def numeric_stats(numbers):
    numbers = sorted(numbers)
    n = len(numbers)

    if not n:
        return {'count': 0}

    mean = math.fsum(numbers) / n
    mid = n // 2

    median = (
        numbers[mid] if n % 2
        else (numbers[mid - 1] + numbers[mid]) / 2
    )

    variance = (
        math.fsum((x - mean) ** 2 for x in numbers) / (n - 1)
        if n > 1 else None
    )

    return {
        'count': n,
        'mean': mean,
        'min': numbers[0],
        'max': numbers[-1],
        'median': median,
        'std_dev_sample': (
            math.sqrt(variance) if variance is not None else None
        )
    }


def categorical_stats(values):
    counts = Counter(values)

    top = sorted(
        counts.items(),
        key=lambda pair: (-pair[1], pair[0])
    )[:5]

    return {
        'count': len(values),
        'unique': len(counts),
        'mode': top[0][0] if top else None,
        'mode_frequency': top[0][1] if top else None,
        'top_5': json.dumps(top, ensure_ascii=False)
    }


def infer_types(columns, rows):
    types = {}

    for index, name in enumerate(columns):
        values = [
            row[index] for row in rows
            if row[index] is not None
        ]

        if not values:
            types[name] = 'empty'

        elif name.lower() in IDENTIFIERS or name.lower().endswith('_id'):
            types[name] = 'categorical'

        elif all(as_number(value) is not None for value in values):
            types[name] = 'numeric'

        else:
            types[name] = 'categorical'

    return types


def summarize_column(values, name, kind, total_rows):
    nonmissing = [value for value in values if value is not None]
    missing_count = total_rows - len(nonmissing)

    result = {
        'column': name,
        'data_type': kind,
        'count': len(nonmissing),
        'missing_count': missing_count,
        'missing_percentage': (
            missing_count / total_rows * 100
            if total_rows else 0.0
        )
    }

    if kind == 'numeric':
        numbers = [as_number(value) for value in nonmissing]
        result.update(numeric_stats(numbers))
    else:
        result.update(categorical_stats(nonmissing))

    return result


def summarize_group(columns, rows, types, group_key=None):
    total_rows = len(rows)

    for index, name in enumerate(columns):
        values = [row[index] for row in rows]

        result = summarize_column(
            values,
            name,
            types[name],
            total_rows
        )

        result['group_rows'] = total_rows

        if group_key is not None:
            result.update(group_key)

        yield result


def load_dataset(path):
    with path.open(
        'r',
        encoding='utf-8-sig',
        newline=''
    ) as handle:

        reader = csv.DictReader(handle)
        columns = reader.fieldnames

        if not columns:
            raise ValueError('The CSV has no header columns.')

        if len(columns) != len(set(columns)):
            raise ValueError('Duplicate column names detected.')

        rows = []

        for row in reader:
            rows.append(
                tuple(clean_value(row.get(name)) for name in columns)
            )

    return columns, rows


def write_dataset_summary(columns, rows, types, output_dir):
    output_path = output_dir / 'pure_python_dataset_stats.csv'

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

        for result in summarize_group(columns, rows, types):
            writer.writerow(result)

            print(
                f"{result['column']} "
                f"({result['data_type']}) | "
                f"Count: {result['count']:,} | "
                f"Missing: {result['missing_count']:,} | "
                f"Missing %: {result['missing_percentage']:.4f}"
            )

    print(f'\nDataset statistics saved: {output_path}')


def grouped_analysis(columns, rows, types, group_columns, output_dir):
    indexes = [columns.index(name) for name in group_columns]

    groups = defaultdict(list)

    for row in rows:
        key = tuple(row[index] for index in indexes)
        groups[key].append(row)

    group_name = '_'.join(group_columns)

    output_path = (
        output_dir / f'pure_python_by_{group_name}.csv.gz'
    )

    print(f'\nGrouping by: {", ".join(group_columns)}')
    print(f'Total groups: {len(groups):,}')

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

        sorted_keys = sorted(
            groups,
            key=lambda key: tuple(
                (value is not None, value or '')
                for value in key
            )
        )

        for group_number, key in enumerate(sorted_keys, start=1):

            group_rows = groups[key]
            group_key = dict(zip(group_columns, key))

            for result in summarize_group(
                columns,
                group_rows,
                types,
                group_key
            ):
                writer.writerow(result)

            if group_number % 10000 == 0:
                print(
                    f'Processed {group_number:,} '
                    f'of {len(groups):,} groups'
                )

    print(f'Grouped statistics saved: {output_path}')

    return len(groups)


def analyze(path, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)

    print('Research Task 2 - Pure Python')
    print(f'Dataset: {path.name}')
    print('Loading dataset...')

    columns, rows = load_dataset(path)

    required = {'page_id', 'ad_id'}
    missing_columns = required.difference(columns)

    if missing_columns:
        raise ValueError(
            f'Required columns missing: {sorted(missing_columns)}'
        )

    print(f'Total rows: {len(rows):,}')
    print(f'Total columns: {len(columns)}')

    print('\nInferring column types...')
    types = infer_types(columns, rows)

    print('\nDATASET-LEVEL STATISTICS')
    write_dataset_summary(
        columns, rows, types, output_dir
    )

    print('\nGROUPED ANALYSIS')

    page_groups = grouped_analysis(
        columns,
        rows,
        types,
        ['page_id'],
        output_dir
    )

    page_ad_groups = grouped_analysis(
        columns,
        rows,
        types,
        ['page_id', 'ad_id'],
        output_dir
    )

    summary = {
        'dataset': path.name,
        'total_rows': len(rows),
        'total_columns': len(columns),
        'page_id_groups': page_groups,
        'page_id_ad_id_groups': page_ad_groups,
        'inferred_types': types
    }

    summary_path = output_dir / 'pure_python_summary.json'

    with summary_path.open('w', encoding='utf-8') as handle:
        json.dump(summary, handle, indent=4)

    print('\nANALYSIS COMPLETE')
    print(f'Total rows: {len(rows):,}')
    print(f'Total columns: {len(columns)}')
    print(f'Page groups: {page_groups:,}')
    print(f'Page/ad groups: {page_ad_groups:,}')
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
