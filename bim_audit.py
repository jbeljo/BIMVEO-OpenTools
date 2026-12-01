"""Read-only BIM schedule CSV checks. Python 3.10+, standard library only."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def audit(path, id_column, required, delimiter=','):
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter=delimiter, strict=True)
        headers = reader.fieldnames or []
        if len(set(headers)) != len(headers):
            raise ValueError('Duplicate column names in header')
        columns = list(dict.fromkeys([id_column, *required]))
        absent = [name for name in columns if name not in headers]
        if absent:
            raise ValueError('Missing columns: ' + ', '.join(absent))
        rows = []
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f'Inconsistent field count at CSV line {reader.line_num}')
            rows.append((reader.line_num, row))
    ids = Counter(row[id_column].strip() for _, row in rows if row[id_column].strip())
    findings = []
    for line, row in rows:
        identifier = row[id_column].strip()
        for col in columns:
            if not row[col].strip():
                findings.append({'line': line, 'id': identifier, 'column': col, 'issue': 'missing_value'})
        if identifier and ids[identifier] > 1:
            findings.append({'line': line, 'id': identifier, 'column': id_column, 'issue': 'duplicate_id'})
    return {'rows_checked': len(rows), 'rows_with_findings': len({f['line'] for f in findings}), 'findings_count': len(findings), 'findings': findings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file', type=Path)
    parser.add_argument('--id-column', default='ElementId')
    parser.add_argument('--required', nargs='+', default=['Category', 'Type'])
    parser.add_argument('--delimiter', choices=[',', ';', 'tab'], default=',')
    parser.add_argument('--output', type=Path, help='JSON report (must not be input file)')
    args = parser.parse_args(argv)
    try:
        if args.output and args.output.resolve() == args.csv_file.resolve():
            raise ValueError('Output must differ from input')
        result = audit(args.csv_file, args.id_column, args.required, '\t' if args.delimiter == 'tab' else args.delimiter)
        report = json.dumps(result, indent=2, ensure_ascii=False)
        if args.output:
            args.output.write_text(report + '\n', encoding='utf-8')
        else:
            print(report)
        return 1 if result['findings_count'] else 0
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        parser.exit(2, f'Error: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
