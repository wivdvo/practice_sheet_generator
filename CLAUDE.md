# Practice Sheet Generator

A Streamlit app that generates practice questionnaires using the DeepSeek API.

## Running

```bash
inv run        # production
inv run_dev    # with auto-reload on save
```

## How it works

1. User selects a subject (loaded from `./subjects/*.json`), model, difficulty, language, and a topic or uploads reference material (PDF/TXT/MD).
2. The app builds a prompt and streams a response from the DeepSeek API.
3. Generated questions are parsed and saved as a session JSON in `./sessions/`.
4. The sidebar lists past sessions; clicking one loads it for review or to generate more questions.

## Project structure

```
app.py              # Entry point
tasks.py            # Invoke task runner (setup / run / run_dev)
subjects/           # Subject config JSONs (one per subject)
sessions/           # Saved session JSONs (auto-created)
tools/
  api.py            # DeepSeek API streaming + question parsing
  config.py         # Model list and directory paths
  data.py           # Load/save subjects and sessions, file text extraction
  dev_mode.py       # Dev mode helpers (prompt preview, reasoning display)
  generation.py     # Generation form UI
  prompts.py        # Prompt construction
  question.py       # Question card rendering
  session.py        # Active session view + "generate more" UI
  sidebar.py        # Sidebar with session list
  styles.py         # Custom CSS
```

## Subject config format (`subjects/*.json`)

Key fields: `id`, `name`, `enabled`, `order`, `language`, `difficulty_string`, `output_format`.

## Models

Configured in `tools/config.py`:
- **DeepSeek v4 Pro** (`deepseek-v4-pro`)
- **DeepSeek v4 Flash** (`deepseek-v4-flash`)

## Dev mode

Toggle in the sidebar to show prompt previews and full model reasoning output.

## References
For questions regarding the deepseek api read `./deepseek-api-guide.md`

