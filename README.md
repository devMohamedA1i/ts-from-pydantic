# dev-ts-from-pydantic

Emits clean TypeScript interfaces and discriminated unions from Python (Pydantic-style) class annotations via AST parsing. A Python package for developer tooling, ASTs, code generators, and linters that runs locally, with a test suite designed to pass completely offline.

## Problem

Frontend/backend type drift is a daily tax. This converter reads Python model classes and emits matching TS interfaces, including Literal-discriminated unions.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Convert a models file:

```bash
dev-ts-from-pydantic models.py --output types.ts
```

3. Or print to stdout:

```bash
dev-ts-from-pydantic models.py
```

## Architecture

Annotation mapping: str/int/float/bool scalars, `list[X]` → `X[]`, `Optional[X]` → `X | null` (with `?` when defaulted), `dict` → `Record<string, unknown>`, model references by name. Classes sharing a `Literal[...]` field become a discriminated union alias.

## Usage

```python
from dev_ts_from_pydantic import generate_typescript

print(generate_typescript(py_source))
```

CLI flags: positional `source`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
