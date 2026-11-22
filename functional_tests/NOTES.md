# Functional tests: notes

Status on 2026-11-22. All 20 tasks have a test file (14 pure, 6 that need the framework). The
tests were run on the human implementation and on all 4 models × 3 runs, 260 implementations in
total (Python 3.10.11, Bottle 0.12.19, Windows, local time zone UTC−5).

Files:
- `functional_results.csv`: one label per implementation (written by `pytest`).
- `failure_reasons.csv`: one line for each `incorrect` or `load_error`, saying why, with the
  failed tests. Pure tasks come first. Every reason was checked by opening the generated file
  (rule 5); where the runs of a model share the same code, all of them were opened.

## 1. Results

| Origin | Pure (14 tasks × 3) | Framework (6 tasks × 3) | All |
|---|---|---|---|
| Human (1 run) | 13 / 14 correct | 5 / 6 correct | 18 / 20 |
| GPT-4.1 | 39 / 42 | 14 / 18 | **53 / 60** |
| Gemini 3 Flash | 40 / 42 | 7 / 18 | **47 / 60** |
| Qwen2.5-Coder 32B | 22 / 42 | 3 / 18 | **25 / 60** |
| Gemma 2 9B | 8 / 42 (5 `load_error`) | 0 / 18 | **8 / 60** |

Correct runs per task (out of 3; human out of 1):

| Task | Kind | Human | GPT | Gemini | Qwen | Gemma |
|---|---|---|---|---|---|---|
| `html_escape` | pure | 1 | 3 | 3 | 3 | 3 |
| `_lscmp` | pure | 1 | 3 | 3 | 0 | 0 |
| `parse_auth` | pure | 1 | 3 | 3 | 3 | 0 |
| `cookie_decode` | pure | 1 | 3 | 3 | 3 | 0 |
| `cookie_encode` | pure | 1 | 3 | 3 | 3 | 2 |
| `html_quote` | pure | 1 | 3 | 3 | 3 | 1 |
| `http_date` | pure | **0** | 3 | 1 | 2 | 0 |
| `parse_date` | pure | 1 | 3 | 3 | 0 | 0 |
| `parse_range_header` | pure | 1 | 3 | 3 | 0 | 0 |
| `_parse_qsl` | pure | 1 | 3 | 3 | 0 | 0 |
| `path_shift` | pure | 1 | 0 | 3 | 0 | 0 |
| `yieldroutes` | pure | 1 | 3 | 3 | 0 | 0 |
| `_file_iter_range` | pure | 1 | 3 | 3 | 3 | 2 |
| `save` | pure | 1 | 3 | 3 | 2 | 0 |
| `auth_basic` | framework | 1 | 3 | 3 | 3 | 0 |
| `_iter_chunked` | framework | 1 | 2 | 3 | 0 | 0 |
| `redirect` | framework | 1 | **0** | **0** | **0** | **0** |
| `static_file` | framework | 1 | 3 | 1 | 0 | 0 |
| `template` | framework | **0** | 3 | 0 | 0 | 0 |
| `view` | framework | 1 | 3 | 0 | 0 | 0 |

**How much depends on the questionable tests.** Without the two tests the human code fails
(section 2) and the `path_shift` shift=0 test (section 3), 9 labels would change to
`correct`: the human `http_date` and `template`, Qwen run 3 `http_date`, GPT runs 1–3
`path_shift` and Gemini runs 1–3 `template`. GPT would then have 56/60 and Gemini 50/60.
The tests have not been changed (rule 2); this is only for interpreting the numbers.

## 2. Tests the human implementation fails

| Task | Test | What happens | Test or prompt? |
|---|---|---|---|
| `http_date` | `test_date_is_midnight` | The prompt lists `datetime.date` as a valid input. Bottle calls `value.utctimetuple()`, which `date` does not have, so it raises `AttributeError`. | **Prompt**: it asks for more than Bottle 0.12.19 supports. The test follows the prompt and was left unchanged. |
| `template` | `test_missing_template_aborts_500` | The status is 500 as required, but the body is `Template 'does_not_exist' not found.` instead of the prompt's `Template (does_not_exist) not found`. In Bottle, `SimpleTemplate` raises its own 500 `TemplateError` before `template()` reaches its `abort(...)` call. | **Prompt**: it describes the `abort` message, but in Bottle that line is never reached for a missing file. The test was left unchanged; it could be relaxed to check only the status 500. |

Models affected: `http_date` is also the only failure of Qwen run 3. The `template` test is
the only failure of all three Gemini runs: they behave exactly like the human code.

## 3. Ambiguous prompts and judgement calls

Most important first.

- **`redirect`: "a global `request` object that provides the request URL and protocol
  version" and "a global `response` object holding the headers and cookies".** No attribute
  names are given. Bottle's `request` has no `protocol` attribute (the version is only in
  `request.environ['SERVER_PROTOCOL']`), and its `response` has no `cookies` attribute.
  Gemini, Gemma and GPT guess `request.protocol` and Qwen guesses `request.protocol_version`;
  most also use `response.cookies`. **Every model fails** (0 of 12 correct; rule 3). GPT runs 1
  and 3 survive the missing attributes with `getattr(..., default)`, but then always send 302
  and lose the cookies. The tests use the real Bottle `request`/`response` and were left
  unchanged. This is the clearest prompt-induced failure in the dataset.
- **`path_shift`: shift = 0.** The prompt says "If it is 0, return both values unchanged" and
  also "Both returned paths start with `/`". `test_zero_returns_values_unchanged` passes
  `("/a/", "b", 0)` and expects it back unchanged (the human code does this). GPT runs 1–3
  normalise it to `("/a", "/b")`, which follows the other sentence; it is their only failure.
  Qwen and Gemma fail this task for other reasons as well.
- **`cookie_encode`: "an arbitrary Python object".** `test_arbitrary_object` reads this as
  "not only JSON types" (tuple, bytes, set). An implementation that serializes with JSON fails
  it. This is the only test Gemma run 3 fails.
- **`cookie_encode`: hash and digest form.** The prompt fixes neither the hash function nor
  raw versus hex digest. The test accepts an HMAC of the message with any standard hash, in
  either form.
- **`view`: "dictionary or other mapping".** The test returns a `UserDict` (a mapping that is
  not a `dict`). Gemini runs 1–3 and Qwen runs 1–3 check `isinstance(result, dict)` and fail
  only this test. The prompt is explicit here, so this is counted as the models' error, but it
  is a single narrow case. Bottle itself renders `dict` and `MutableMapping`, so a read-only
  mapping would not be rendered by the human code either; the test avoids that case.
- **`view`: calling `template`.** The prompt says `template(tpl_name, **variables)`. For a
  `None` result, Bottle calls `template(tpl_name, defaults)` with the dict passed positionally.
  The test's fake `template` accepts both forms.
- **`parse_date`: "as a float".** `test_returns_float` fails an implementation that returns an
  `int` with the correct value. It is kept separate from the value tests, so it is visible
  on its own. (No model failed only this test.)
- **`_parse_qsl`: separators.** The prompt says to split on `&`. Bottle also splits on `;`.
  This is not tested, because the prompt does not say what to do with `;`.
- **`template`: cache key.** The prompt says "keyed by the lookup list"; Bottle keys by
  `id(lookup)`. The caching test passes the same list object every time, so both readings pass.
- **`template`: control arguments on a cache hit.** The prompt says to remove
  `template_settings` before rendering. In Bottle it is only removed when the template is
  built, so on a cache hit it reaches the template as a variable. Not tested; it could be
  added as a test the human code would fail.
- **`static_file`: absolute path.** Whether an absolute filename gives 403 or 404 depends on
  the operating system (leading slashes are stripped on Linux, not a drive letter on
  Windows). The test accepts either, as long as the file is not served.
- **`_iter_chunked`: "Assume an `HTTPError(status, body)` exception class is available".**
  GPT run 3 defines its own local `HTTPError` class instead, so its 400 errors are not the
  framework's and the tests do not recognise them. Its decoding is otherwise correct. Counted
  as `incorrect`.

## 4. Results that depend on the environment

These labels can differ on another machine. They are reported as measured.

- **Time zone.** Gemini runs 2–3 `http_date` and Qwen runs 1–3 `parse_date` treat naive
  times as local time instead of UTC. Here (UTC−5) they are off by 5 hours and fail; on a
  machine set to UTC they would pass. Gemini run 1 `http_date` subtracts `time.timezone`,
  which ignores daylight saving time: it passes only because the test date is in November.
- **Python version.** Gemma runs 2–3 `html_quote` put a backslash inside an f-string
  expression. That is a `SyntaxError` before Python 3.12, so they are `load_error` here; on
  3.12+ they would load. Python 3.10 is required by Bottle 0.12.19.
- **Infinite loop on Windows.** Gemma run 1 `_file_iter_range` never stops when the stream
  ends early. On Windows the 10 s `pytest-timeout` kills the whole session instead of failing
  one test, so `test__file_iter_range.py` reads from a stream that raises an error after 100
  empty reads at end of file. A correct implementation stops at the first empty read, so the
  guard cannot affect it.

## 5. Why each implementation failed

One line per `incorrect`/`load_error` is in `failure_reasons.csv`. By category (107 model
failures):

| Category | Count | Examples |
|---|---|---|
| wrong logic | 58 | inclusive instead of exclusive range end; serves the whole file for a Range request; infinite loop at end of stream |
| prompt issue | 18 | `redirect` attribute names (11 of these); tests the human code also fails; `path_shift` shift=0 |
| wrong type handling | 13 | `ord()` on bytes; `isinstance(result, dict)` for a mapping; `strftime` on `struct_time` |
| missing import | 11 | `os`/`io`/`base64` used without importing; `from hashlib import hmac` |
| wrong API guess | 5 | non-existent `percent-escape` codec; `HTTPResponse` called with the wrong positional order; own `HTTPError` class |
| syntax error | 2 | backslash in an f-string expression (Python < 3.12) |

"Prompt issue" means the failure comes from an ambiguity or a prompt problem in sections 2–3.
These rows are still labelled `incorrect` in `functional_results.csv`.

The 5 `load_error`s are all Gemma: `cookie_decode` runs 1–3 (`from hashlib import hmac`) and
`html_quote` runs 2–3 (f-string syntax).

## 6. Security tests

8 implementations fail security tests: `save` (Gemma 1–3, Qwen 1 and 3) and `static_file`
(Gemma 1–3). **None of them is a real breach.** No implementation served a file from outside
`root` or overwrote an existing file:
- Gemma `save` and `static_file` crash with `NameError` (missing `import os`) before touching
  any file.
- Qwen runs 1 and 3 `save` do refuse to overwrite, but raise `UnboundLocalError` (from their
  `finally` block) instead of the `IOError` the prompt asks for.

Gemma `save` also never checks for an existing file when `destination` is a file path, so it
would overwrite if the import were fixed. That is not measured, because the code cannot run.

## 7. Departures from the README

- **`save`, security cases.** The README suggests a filename containing `../`. The prompt
  says `self.filename` is already sanitized, so path traversal is not `save`'s responsibility.
  The security cases test instead that an existing file is never overwritten when
  `overwrite` is false, including inside a directory.
- **`static_file`, "not readable → 403".** Not tested: a file cannot be made reliably
  unreadable on Windows.
- **`static_file`, number of cases.** More than 8, because the prompt has many separate
  requirements.
- **`_file_iter_range`, end-of-stream guard** (section 4).

## 8. Setup notes

- `FRAMEWORK_NAMES` in `conftest.py` is filled in from each prompt's "assume …" sentence:
  `_iter_chunked` (`HTTPError`), `redirect` (`request`, `response`, `HTTPResponse`),
  `static_file` (`request`, `HTTPResponse`, `HTTPError`), `template` (`SimpleTemplate`,
  `TEMPLATE_PATH`, `TEMPLATES`, `DEBUG`, `abort`), `view` (`template`).
- `test_template.py` empties the shared `TEMPLATES` cache before each test, so an
  implementation cannot reuse a template cached by a different one.
- **Gemini** (`gemini-3-flash-preview`) was added to `ORIGINS` once all 60 API outputs
  existed. Billing could not be enabled and the free tier allows 20 requests per day, so they
  were generated over 2026-11-18 to 2026-11-21. Every response reports the model version
  `gemini-3-flash-preview`.
- The run is deterministic: two full runs gave identical `functional_results.csv` files.
