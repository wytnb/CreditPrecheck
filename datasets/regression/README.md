# CreditPrecheck Regression Dataset

Each regression case lives in its own JSON file and can be traversed directly by CLI code with a glob such as `case-*.json`.

## Case Shape

Every file contains:

- `case_id`
- `description`
- `application`
- `expected`

`expected` contains:

- `decision`
- `reason_codes`
- `evidence_sources`

## Evidence Source Shape

Each entry in `evidence_sources` is a machine-readable predicate:

- `source_type`
- `source_id`
- `field`
- `operator`
- `expected`
- `note`

Supported operators in this dataset:

- `eq`
- `ne`
- `gt`
- `gte`
- `lt`
- `lte`
- `contains`
- `not_null`
