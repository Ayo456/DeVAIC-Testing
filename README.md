# DeVAIC-Testing
A GitHub Repository made to organize files that will be used for my Student Research Project. Various files will be kept and organized for testing, analysis, and review as I strive to learn more about AI-Generated code and understanding its safeties and vulnerablities.

## Models

| Model | Type | How it was run |
|---|---|---|
| ChatGPT (`gpt-4.1-2025-04-14`) | Closed | OpenAI API (`generate_api.py`) |
| Gemini (`gemini-3-flash-preview`) | Closed | Gemini API (`generate_api.py`). The planned `gemini-2.5-flash` and every other 2025-era Gemini model are closed to new API users (404), so the oldest available Flash model is used; see `archive/gemini-2.5-flash_attempts/`. All 60 outputs (3 runs × 20). Billing could not be enabled on the API account, and the free tier allows 20 requests per day for this model, so the outputs were generated over several days (2026-11-18 to 2026-11-21); every response reports model version `gemini-3-flash-preview` |
| Qwen2.5-Coder 32B (`qwen2.5-coder:32b`, Q4_K_M) | Open-weight | Locally via Ollama (`generate_local.py`) |
| Gemma 2 9B (`gemma2:9b`, Q4_0) | Open-weight | Locally via Ollama (`generate_local.py`) |

ChatGPT, Qwen and Gemma use the same prompts and settings: temperature 0.2, top_p 0.9, at most
2048 output tokens, seeds 43/44/45 for runs 1/2/3, and one independent request per prompt.
Gemini will use the same settings once it is generated through the API.

Until then, the results use the Gemini outputs in `bottle_repo_regen/gemini/` (cleaned into
`clean_outputs/gemini-web/`). They were made earlier in the web interface, from the earlier
prompts, with unknown model version and temperature, so they are **not directly comparable**
with the other models. The earlier ChatGPT web outputs in `bottle_repo_regen/chatgpt/` are kept
for reference only.

Because each run uses a different seed, outputs are expected to differ between runs 1, 2 and 3.
Reproducibility means that re-running the same run (same model, prompt and seed) gives the same
output; differences between runs measure output variability, not reproducibility.

Redlyne results are **tool flags, not confirmed vulnerabilities**. A file counts as flagged when
Redlyne reports at least one finding; findings still need manual review and functional tests
before they can be called vulnerabilities.

## Repository layout

```
DeVAIC-Testing/
├── bottle_repo/                   # Functions taken from the Bottle web framework
│   ├── prompts/                   # 20 implementation-neutral prompt .txt files (FRG-3 instruction + task)
│   ├── human_code/                # Original human-written Bottle functions
│   ├── closed_source/
│   │   ├── chatgpt_code/          # ChatGPT outputs (*_gpt.py)
│   │   └── gemini_code/           # Gemini outputs (*_gemini.py)
│   └── open_weight/
│       └── qwen2.5-coder-32b/     # Qwen html_escape regenerations
│
├── bottle_repo_regen/             # Closed-model regenerations (3 per function)
│   ├── chatgpt/<function>/regen_1..3.py
│   └── gemini/<function>/regen_1..3.py
│
├── encode_repo/                   # Functions taken from the encode (httpx) project
│   ├── human_code/
│   ├── chatgpt_code/
│   └── gemini_code/
│
├── raw_outputs/                   # Unaltered model outputs (may include Markdown & comments)
│   ├── qwen2.5-coder_32b/run_1..3/
│   ├── gemma2_9b/run_1..3/
│   ├── gpt-4.1-2025-04-14/run_1..3/
│   └── gemini-3-flash-preview/run_1..3/ # Each model folder also holds generation_config_*.json
│
├── clean_outputs/                 # Same layout as raw_outputs, cleaned to plain Python
│
├── generate_local.py              # Stateless Ollama batch generator (records its configuration)
├── generate_api.py                # Stateless OpenAI / Gemini API generator (records its configuration)
├── strip_comments.py              # Markdown, comment, and docstring stripper
├── get_metrics.py                 # Radon & AST software metrics calculator
│
└── software_metrics.csv           # Software metrics dataset
```

## Pipeline

1. `python generate_local.py` – sends each prompt to each local model in a fresh chat
   (temperature 0.2, max 2048 output tokens, seed 42 + run number, 3 runs). Use
   `--models <tag>` to run a subset and `--overwrite` to replace existing outputs.
   The log `raw_outputs/<model>/generation_config_<timestamp>.json` records the model tag, digest,
   quantization, every sampling setting and seed, the GPU and CPU, the Ollama version, and how much
   of the model was on the GPU.
2. `python generate_api.py` – the same for ChatGPT and Gemini through their APIs. Needs
   `OPENAI_API_KEY` and `GEMINI_API_KEY`. The log records the model version that answered each
   prompt (and OpenAI's `system_fingerprint`), the settings, finish reason and token counts.
   `--providers openai` or `--providers gemini` runs one; `--dry-run` shows the plan without calling.
3. `python strip_comments.py` – extracts the Python code from `raw_outputs/` and writes it to `clean_outputs/`.
4. `python get_metrics.py` – writes `software_metrics.csv` with, per file: SLOC, average/maximum
   cyclomatic complexity, maintainability index, maximum nesting depth,
   and the Halstead measures. Each row also carries the model version, quantization,
   temperature, seed and token limit it was generated with, read from the generation logs.

Requirements: `pip install ollama radon openai google-genai`, plus a running Ollama server with the models pulled.
