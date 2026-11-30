# Repository Guidelines

## Project Structure & Module Organization
- `dasy/`: Core package. Key areas: `compiler.py` (entry), `parser/` (AST, macros, output), `macro/` (syntax rules), `builtin/` (functions, macros).
- `examples/`: Reference Dasy contracts for manual testing.
- `tests/`: Pytest suite targeting compiler behavior and examples.
- `pyproject.toml`: Packaging, dev extras, pytest config; build backend is `hatchling`.
- Docs: `README.org`, `docs.org`, and project notes in the root.

## Build, Test, and Development Commands
- Setup (recommended): `uv sync --extra dev` (installs titanoboa from the git commit pinned in `[tool.uv.sources]`)
- Run CLI: `uv run dasy examples/hello_world.dasy`
- List formats: `uv run dasy --list-formats`
- Tests: `uv run pytest -q`
- Format (check): `uv run black . --check` (auto-fix: drop `--check`)
- Without uv: `pip install -e .[dev] "titanoboa @ git+https://github.com/vyperlang/titanoboa@710369bdec0e2a4cf29bde52802bba0c02eeb190" && pytest -q` (PyPI titanoboa does not support Vyper 0.5)

## Coding Style & Naming Conventions
- Python: Black-formatted, 4-space indent, snake_case for modules/functions, CapWords for classes.
- Hy/Lisp: Prefer kebab-case for macro/function names in `.hy` where idiomatic; keep files within `dasy/parser` or `dasy/builtin`.
- Imports: standard library → third-party → local. Avoid circular imports (see `dasy.main`).
- Logging: configure in CLI; library code should not call `basicConfig`.

## Testing Guidelines
- Framework: `pytest`. EVM tests use `titanoboa` (import `boa`) and Vyper 0.5.0b2. `tests/test_dasy_vyper.py` reruns `tests/test_dasy.py` under the dasy2vyper, roundtrip, and Venom `-O1` pipelines.
- Location/naming: place tests in `tests/`, name `test_*.py`.
- Run: `uv run pytest -q`. Keep warnings clean (warnings are errors by default).
- Add minimal, focused tests for new syntax or compiler behavior; prefer example-driven tests under `examples/` when helpful.

## Commit & Pull Request Guidelines
- Style: Conventional prefixes seen in history (e.g., `tests:`, `cli:`, `build:`, `docs:`, `parser:`, `feat:`). Example: `parser: fix include! path resolution`.
- Commits: small, focused; include rationale when touching compiler or parser.
- PRs: target `main`; include description, linked issues, before/after notes or CLI output; add/adjust tests; ensure `pytest` and `black` pass.

## Security & Configuration Tips
- Supported Python: 3.11. Vyper pinned to `0.5.0b2`.
- Determinism: pin EVM version when needed via `--evm-version cancun` or `(pragma :evm-version cancun)`.
- Formally verified pipeline (Venom IR at `-O1`): `--experimental-codegen -O 1` or `(pragma :experimental-codegen)` + `(pragma :optimize 1)`. `tests/test_pipeline.py` checks that Dasy and its dasy2vyper output compile to identical bytecode there.
- No network requirements to compile. Review macros carefully; they run at compile time.
