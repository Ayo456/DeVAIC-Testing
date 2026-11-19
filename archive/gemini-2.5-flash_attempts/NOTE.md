# Gemini 2.5 Flash API attempts (not used)

The study plan was to generate the Gemini outputs with `gemini-2.5-flash` through
the Gemini API (`generate_api.py`). No output was ever produced. These are the
configuration logs of the three attempts:

| Log | Result |
|---|---|
| `generation_config_20261028_023106.json` | Stopped on the first call: `400 API_KEY_INVALID` (bad API key). |
| `generation_config_20261118_084738.json` | Stopped on the first call: `404 NOT_FOUND`, "models/gemini-2.5-flash is no longer available to new users". |
| `generation_config_20261118_085127.json` | Same 404 as above. |

With a valid key, Google no longer serves `gemini-2.5-flash` to new API accounts.
On 2026-11-18 every Gemini model this key lists was tested with the study settings
(temperature 0.2, top_p 0.9, top_k 40, seed 43, thinking budget 0). All 2025-era
models returned 404: `gemini-2.5-flash-preview-04-17`, `gemini-2.5-flash`,
`gemini-2.5-flash-lite`, `gemini-2.5-pro`, `gemini-2.0-flash(-001)` and
`gemini-2.0-flash-lite-001`.

The study therefore uses `gemini-3-flash-preview`: the oldest model that answered,
in the same Flash tier as the planned model, and with thinking turned off like
gpt-4.1. It is newer than gpt-4.1 (2025-04-14) and a preview model; the model
version that answered each request is logged in its `generation_config_*.json`.
