# BIMVEO OpenTools

Early-stage open-source utilities for architecture, engineering and construction (AEC). The initial tool checks BIM schedule data exported to CSV without modifying the source model or CSV.

## BIM Schedule Audit — v0.1.0

Checks missing required values and duplicate identifiers in tabular BIM exports. Useful for preliminary data quality checks before documentation or handover. Works offline with Python 3.10+ and requires no third-party packages.

### Quick start

```sh
python bim_audit.py examples/sample.csv --required Category Type Mark --output report.json
```

Prepare a UTF-8 CSV with a header row and a unique element identifier column. Export or convert your BIM schedule to this format first; adjust column names and separator to match the export. For instance:

```sh
python bim_audit.py my_schedule.csv --id-column ID --required Category Type Mark --delimiter ';' --output report.json
```

Use `--delimiter tab` for tab-separated text. Matching column names and identifiers is case-sensitive. Leading and trailing whitespace is ignored in values. Each duplicate occurrence is reported separately. Line numbers refer to the end of each CSV record, including the header. Check duplicate identifiers only for schedules where identifiers are expected to be unique; grouped or repeated rows may be valid. Exit status: 0 no findings, 1 findings, 2 invalid input or I/O error. JSON contains row counts and individual findings.

### Tests

```sh
python -m unittest discover -s tests -v
```

The included example is synthetic and contains deliberate issues. No client data is included. This version has been tested on synthetic CSV files; it has not been validated against live Revit or IFC models. It is not a native Revit add-in, an IFC parser, or a regulatory compliance checker. No adoption, download or dependency metrics are claimed.

### Roadmap (proposed, not implemented)

- Configurable audit profiles and additional checks.
- Optional IFC integration and interoperability checks.
- Documentation and examples for real-world BIM workflows, using anonymized data.

Contributions and reproducible issue reports are welcome. Do not share confidential project information. MIT license.
