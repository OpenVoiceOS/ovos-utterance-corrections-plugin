# AGENTS.md

An OVOS utterance transformer plugin. It replaces text in STT output with rules from three JSON files of the user.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_utterance_corrections_transformer/__init__.py` | `UtteranceCorrectionsPlugin`, the only source file with logic |
| `ovos_utterance_corrections_transformer/version.py` | Version block that the release workflows change |
| `pyproject.toml` | Metadata and the `opm.transformer.text` entry point |
| `tests/test_plug.py` | Unit tests of `transform` |
| `README.md`, `docs/` | User documentation |
| `docs/check_examples.py` | Compares the documentation with the source and the tests |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest tests
uvx ruff check .
python3 docs/check_examples.py
```

## CI

The workflow files in `.github/workflows/` call the shared workflows of `OpenVoiceOS/gh-automations`. The exception is `conventional-label.yml`, which adds labels to pull requests with the action `bcoe/conventional-release-labels`.

| Workflow file | What it does |
| :--- | :--- |
| `build-tests.yml` | Builds the package, installs it with the `test` extra and runs `pytest tests` |
| `coverage.yml` | Measures the coverage of `ovos_utterance_corrections_transformer` on `tests` |
| `lint.yml` | Runs `ruff check`, which does not fail the job. Runs `actionlint` on the workflow files. A finding of `actionlint` fails the job |
| `opm-check.yml` | Checks the plugin entry point |
| `license_check.yml`, `pip_audit.yml` | Check the licenses and the known vulnerabilities of dependencies |
| `repo-health.yml`, `release-preview.yml` | Read `version.py` |

## Rules

- Do not edit `version.py`. Keep the `START_VERSION_BLOCK` and `END_VERSION_BLOCK` lines.

- Keep `import regex` as a module import. A test patches `regex.compile` in this module.

- The entry point name and the settings name differ. The entry point is `ovos-utterance-corrections-plugin`. The settings key is the `name` default, `ovos-utterance-corrections`.

- The tests construct the plugin, which reads the correction files of the user. Set `XDG_DATA_HOME` to an empty folder for a clean run.

- The example table in `docs/corrections.md` and the Python example in `README.md` come from test assertions. Change the test and the example together.
