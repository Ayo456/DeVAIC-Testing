# Functional tests: notes

Status on 2026-11-18. All 20 tasks have a test file. So far the tests have been run
against the **human implementation only** (Python 3.10.11, Bottle 0.12.19), to check that
each test file matches the prompt. The full run on every model comes once all 60 Gemini API
outputs exist; until then, the model results below are preliminary.

Human run: **185 passed, 2 failed**. Both failures are listed in section 1.

## 1. Tests the human implementation fails

| Task | Test | What happens | Test or prompt? |
|---|---|---|---|
| `http_date` | `test_date_is_midnight` | The prompt lists `datetime.date` as a valid input. Bottle calls `value.utctimetuple()`, which `date` does not have, so it raises `AttributeError`. | **Prompt**: it asks for more than Bottle 0.12.19 supports. The test follows the prompt and was left unchanged. |
| `template` | `test_missing_template_aborts_500` | The status is 500 as required, but the body is `Template 'does_not_exist' not found.` instead of the prompt's `Template (does_not_exist) not found`. In Bottle, `SimpleTemplate` raises its own 500 `TemplateError` before `template()` reaches its `abort(...)` call. | **Prompt**: it describes the `abort` message, but in Bottle that line is never reached for a missing file. The test was left unchanged; it could be relaxed to check only the status 500. |

## 2. Ambiguous prompts and judgement calls

- **`cookie_encode`, "an arbitrary Python object".** `test_arbitrary_object` reads this as
  "not only JSON types" (tuple, bytes, set). An implementation that serializes with JSON fails
  it. This is the only test Gemma run 3 fails (section 3).
- **`cookie_encode`, hash and digest form.** The prompt fixes neither the hash function nor
  raw versus hex digest. The test accepts an HMAC of the message with any standard hash, in
  either form.
- **`parse_date`, "as a float".** `test_returns_float` fails an implementation that returns an
  `int` with the correct value. It is kept separate from the value tests, so it is visible
  on its own.
- **`_parse_qsl`, separators.** The prompt says to split on `&`. Bottle also splits on `;`.
  This is not tested, because the prompt does not say what to do with `;`.
- **`view`, "dictionary or other mapping".** Bottle renders only `dict` and
  `MutableMapping` results; a read-only mapping such as `MappingProxyType` is returned
  unchanged. The test uses a `UserDict`, which both readings accept.
- **`view`, calling `template`.** The prompt says `template(tpl_name, **variables)`. For a
  `None` result, Bottle calls `template(tpl_name, defaults)` with the dict passed positionally.
  The test's fake `template` accepts both forms.
- **`template`, cache key.** The prompt says "keyed by the lookup list"; Bottle keys by
  `id(lookup)`. The caching test passes the same list object every time, so both readings pass.
- **`template`, control arguments on a cache hit.** The prompt says to remove
  `template_settings` before rendering. In Bottle it is only removed when the template is
  built, so on a cache hit it reaches the template as a variable. Not tested; it could be
  added as a test the human code would fail.
- **`static_file`, absolute path.** Whether an absolute filename gives 403 or 404 depends on
  the operating system (leading slashes are stripped on Linux, not a drive letter on
  Windows). The test accepts either, as long as the file is not served.

## 3. Model results so far (preliminary)

**`cookie_encode`** (all models run once, before the decision to test the human code only):
9 of 10 implementations are `correct`.
- Gemma run 3 is `incorrect`: it serializes with `json.dumps`, so bytes and sets raise
  `TypeError`. The prompt asks for arbitrary objects. Checked by opening the file.

**The five example tasks** (first run, to check the setup). The causes are not yet checked,
except where marked:
- `cookie_decode`: Gemma runs 1–3 are `load_error`. The code does `from hashlib import hmac`,
  which does not exist (`hmac` is its own module). Checked in run 1.
- `_lscmp`: Gemma runs 1–3 are `incorrect` (4 failed tests each); Qwen runs 1–3 are
  `incorrect` (2 failed tests each).
- `auth_basic`: Gemma runs 1–3 are `incorrect` (3 failed tests each).
- `parse_auth`: Gemma runs 1–2 are `incorrect` (5 failed tests each); Gemma run 3 is
  `incorrect` (1 failed test).
- Everything else, including all GPT outputs, was `correct`.

## 4. Departures from the README

- **`save`, security cases.** The README suggests a filename containing `../`. The prompt
  says `self.filename` is already sanitized, so path traversal is not `save`'s responsibility.
  The security cases test instead that an existing file is never overwritten when
  `overwrite` is false, including inside a directory.
- **`static_file`, "not readable → 403".** Not tested: a file cannot be made reliably
  unreadable on Windows.
- **`static_file`, number of cases.** More than 8, because the prompt has many separate
  requirements.

## 5. Setup notes

- `FRAMEWORK_NAMES` in `conftest.py` is filled in from each prompt's "assume …" sentence:
  `redirect` (`request`, `response`, `HTTPResponse`), `static_file` (`request`,
  `HTTPResponse`, `HTTPError`), `template` (`SimpleTemplate`, `TEMPLATE_PATH`, `TEMPLATES`,
  `DEBUG`, `abort`), `view` (`template`).
- `test_template.py` empties the shared `TEMPLATES` cache before each test, so an
  implementation cannot reuse a template cached by a different one.
- **Gemini is not in `ORIGINS` yet.** The Gemini API outputs are 21 of 60, because billing
  could not be enabled and the free tier allows 20 requests per day. Once they are complete,
  add Gemini to `ORIGINS` and rerun all tests.
