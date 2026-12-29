"""Research Task 2: Cross-library statistical validation."""

import csv
import json
import math
from pathlib import Path


RESULTS_DIR = Path('results')

csv.field_size_limit(100_000_000)

LIBRARIES = [
    'pure_python',
    'pandas',
    'polars'
]

NUMERIC_FIELDS = [
    'group_rows',
    'count',
    'missing_count',
    'missing_percentage',
    'mean',
    'min',
    'max',
    'median',
    'std_dev_sample',
    'unique',
    'mode_frequency'
]

TEXT_FIELDS = [
    'data_type',
    'mode',
    'top_5'
]

FIELDS = NUMERIC_FIELDS + TEXT_FIELDS

REL_TOLERANCE = 1e-9
ABS_TOLERANCE = 1e-9


def load_statistics(library):

    path = RESULTS_DIR / f'{library}_dataset_stats.csv'

    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open(
        'r',
        encoding='utf-8-sig',
        newline=''
    ) as handle:

        reader = csv.DictReader(handle)

        required = {'column', *FIELDS}

        missing_fields = required.difference(
            reader.fieldnames or []
        )

        if missing_fields:
            raise ValueError(
                f'{library}: Missing fields: {missing_fields}'
            )

        rows = {}

        for row in reader:
            column = row['column']

            if column in rows:
                raise ValueError(
                    f'{library}: Duplicate column: {column}'
                )

            rows[column] = row

        return rows


def values_match(field, first, second):

    if first == second:
        return True

    if first in ('', None) and second in ('', None):
        return True

    if first in ('', None) or second in ('', None):
        return False

    if field in NUMERIC_FIELDS:

        try:
            return math.isclose(
                float(first),
                float(second),
                rel_tol=REL_TOLERANCE,
                abs_tol=ABS_TOLERANCE
            )

        except (ValueError, TypeError):
            return False

    if field == 'top_5':

        try:
            return json.loads(first) == json.loads(second)

        except (ValueError, TypeError):
            return False

    return first == second


def compare_statistics(reference, target, target_name):

    comparisons = 0
    mismatches = []

    all_columns = sorted(
        set(reference) | set(target)
    )

    for column in all_columns:

        if column not in reference or column not in target:

            mismatches.append({
                'column': column,
                'field': 'column_presence'
            })

            continue

        for field in FIELDS:

            comparisons += 1

            first = reference[column][field]
            second = target[column][field]

            if not values_match(field, first, second):

                mismatches.append({
                    'column': column,
                    'field': field,
                    'pure_python': first,
                    target_name: second
                })

    print(f'\nPure Python vs. {target_name.upper()}')
    print(f'Columns checked: {len(all_columns)}')
    print(f'Statistical fields compared: {comparisons:,}')
    print(f'Mismatches: {len(mismatches):,}')

    if mismatches:

        print('VALIDATION STATUS: DIFFERENCES FOUND')

        for mismatch in mismatches[:10]:

            print(
                f"Column: {mismatch['column']} | "
                f"Field: {mismatch['field']}"
            )

    else:

        print('VALIDATION STATUS: PASSED')

    return {
        'columns_checked': len(all_columns),
        'fields_compared': comparisons,
        'mismatch_count': len(mismatches),
        'passed': len(mismatches) == 0
    }


def main():

    print('RESEARCH TASK 2')
    print('CROSS-LIBRARY STATISTICAL VALIDATION')
    print('=' * 45)

    datasets = {
        library: load_statistics(library)
        for library in LIBRARIES
    }

    report = {
        'relative_tolerance': REL_TOLERANCE,
        'absolute_tolerance': ABS_TOLERANCE
    }

    reference = datasets['pure_python']

    for library in ['pandas', 'polars']:

        report[library] = compare_statistics(
            reference,
            datasets[library],
            library
        )

    all_passed = all(
        report[library]['passed']
        for library in ['pandas', 'polars']
    )

    report['overall_passed'] = all_passed

    output_path = RESULTS_DIR / 'validation_summary.json'

    with output_path.open(
        'w',
        encoding='utf-8'
    ) as handle:

        json.dump(report, handle, indent=4)

    print('\n' + '=' * 45)

    if all_passed:
        print('OVERALL VALIDATION: PASSED')
    else:
        print('OVERALL VALIDATION: REVIEW REQUIRED')

    print(f'Validation report saved: {output_path}')


if __name__ == '__main__':
    main()