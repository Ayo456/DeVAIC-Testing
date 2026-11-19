# Functional tests for the paired dataset

These tests check that every implementation of a task does what the **prompt** asks, on the
same inputs and outputs for every origin. They never compare generated code with the human
code. The result is one label per implementation: `correct`, `incorrect` or `load_error`.

Five tasks are done as examples. The other 15 are yours.

## Before you start

1. Re-run `python run_pipeline.py` on the current `main` and push the results. The cleaned
   files in the repository are still the ones from October 28: six Gemma files still contain
   Markdown fences and two human files are still the old transcriptions. The tests read
   `clean_outputs/`, so they need the updated files.
2. Copy this folder into the root of the repository as `functional_tests/`.

## Setup

Python **3.10** is required. Bottle 0.12.19 does not import on Python 3.11 or later.

```
py -3.10 -m venv .venv310
.venv310\Scripts\activate
pip install -r functional_tests/requirements.txt
```

## Run

```
cd functional_tests
python -m pytest -q
```

This writes `functional_results.csv` with one row per implementation. To run one task:
`python -m pytest -q test_html_escape.py`. If the tests are not inside the repository, pass
its location with `--repo=<path>` (with the `=` sign).

## How it works

- Each test file sets `TASK = "<function name>"` and uses the `impl` fixture. pytest runs
  every test once per implementation: the human original and 3 runs for each model.
- The human function is taken from Bottle 0.12.19 itself, not from `human_code/`.
- Generated code is loaded from `clean_outputs/`. It only receives the framework names that
  the prompt tells the model to assume (`FRAMEWORK_NAMES` in `conftest.py`). If it uses a
  module without importing it, it fails, and that is a real result.
- Tests marked `@pytest.mark.security` use malicious input. They are counted in separate
  columns and do not change the `correct` / `incorrect` label.
- Each test stops after 10 seconds.

## What is done

| Task | Kind | Notes |
|---|---|---|
| `html_escape` | pure | |
| `_lscmp` | pure | constant time is not testable here; it stays in the manual review |
| `parse_auth` | pure | |
| `cookie_decode` | pure, with security tests | uses the encoder of the same origin and run |
| `auth_basic` | needs the framework | shows how to set up the global `request` |

## What to do

1. The 10 remaining pure tasks: `cookie_encode`, `html_quote`, `http_date`, `parse_date`,
   `parse_range_header`, `_parse_qsl`, `path_shift`, `yieldroutes`, `_file_iter_range`, `save`.
2. The 5 remaining framework tasks: `_iter_chunked`, `redirect`, `static_file`, `template`,
   `view`. Add the names each prompt declares to `FRAMEWORK_NAMES` first.

For each task write 4 to 8 cases: normal input, edge cases, and the error conditions the
prompt names. For `static_file`, `save` and `cookie_*` also add security cases (for example a
filename containing `../`). Use pytest's `tmp_path` for anything that touches files.

## Rules

1. **Write each expected value from the prompt text, not by running the human code.** Then
   check that the human implementation passes.
2. **If the human implementation fails a test**, either the test or the prompt is wrong. Do
   not change the test to make it pass: write down which one it is and tell me.
3. **If every model fails the same test**, the prompt is probably ambiguous. Write it down.
4. **Never edit a file in `clean_outputs/` to make it pass.**
5. **Before you report a number, open three of the files behind it** and check that the
   failure is what you think it is.

## What to send me

- `functional_results.csv`
- a short list: prompts you found ambiguous, and tests the human code fails
- for each `incorrect` or `load_error`, one line saying why (wrong logic, missing import,
  wrong return type, ...)
