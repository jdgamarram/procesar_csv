# AGENTS.md

## Entry points

Two parallel CLI scripts exist:

- `python src/logica/procesador.py <csv>` (simpler, `analizar_csv`) — also runnable as `python -m src.logica.procesador`
- `python process_data.py <csv>` (refactored with argparse, logging, export `--output`/`--format`, `--log`)

Dual implementation: `process_data.py` was a refactor exercise. The `src/logica/procesador.py` module is tested; `process_data.py` has no tests. If improving one, check if the same change applies to the other.

`src/modelo/` and `src/vista/` are empty stubs from an initial MVC scaffolding — not wired to anything.

## Key conventions

- **Docstrings**: Google style.
- **Statistics**: Uses `statistics` stdlib module (mean/median/stdev), not numpy.
- **Pandas**: Used for CSV reading (`pd.read_csv`), NaN handling, and `select_dtypes`.
- **Delimiter detection**: Samples first 5 lines, counts `,` `;` `\t`, picks max.
- **No packaging**: No `pyproject.toml`/`setup.cfg`. Install deps via `pip install pandas`.
- **No lint/typecheck**: Ruff, mypy, etc. are not configured. `process_data.py` has more type annotations than `procesador.py`.

## Tests

```bash
# All tests
python -m pytest tests/ -v
# With coverage
python -m pytest tests/ --cov=src.logica.procesador --cov-report=term-missing
```

- Uses `pytest-mock` (`mocker` fixture) and `tmp_path` for file fixtures.
- Tests cover delimiter detection, stats computation, null handling, errors (empty/missing/invalid strategy), and mocking.

## Files to know

| File | Role |
|---|---|
| `src/logica/procesador.py` | Main library + CLI (tested) |
| `process_data.py` | Refactored version (untested) |
| `tests/test_procesador.py` | All tests |
| `prompt*.md` | AI prompt artifacts, not project docs |
| `ejemplo.csv` / `salida.json` | Sample data / expected output |
