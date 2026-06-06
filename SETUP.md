# Setup Guide

## Quick Start with Invoke (Recommended)

```bash
# One-time setup (creates venv and installs dependencies)
invoke setup

# Configure your API key
cp .env.example .env
# Edit .env file and add your DEEPSEEK_API_KEY

# Run the app
invoke run
```

That's it! The app will open in your browser at `http://localhost:8501`

## Manual Setup

If you prefer not to use invoke:

```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your DEEPSEEK_API_KEY

# Run the app
streamlit run app.py
```

## Getting Your DeepSeek API Key

1. Sign up at [DeepSeek](https://www.deepseek.com/)
2. Generate an API key from your account dashboard
3. Add it to your `.env` file:
   ```
   DEEPSEEK_API_KEY=your_actual_key_here
   ```

---

## Application Structure

```
practice_sheet_generator/
├── app.py                      # Main Streamlit application
├── subject_loader.py           # Load subject configurations
├── session_manager.py          # Manage saved sessions
├── api_client.py              # DeepSeek API integration
├── config/
│   └── subjects/
│       ├── mathematics.json    # Default Mathematics subject
│       └── physics.json.example# Example Physics subject (disabled)
├── sessions/                   # Auto-created for saved questionnaires
├── requirements.txt            # Dependencies
├── .env                       # API key (git-ignored)
├── README.md                  # Full documentation
└── SETUP.md                   # This file
```

---

## Features Overview

### 1. Subject System
The app comes with **Mathematics** enabled by default. You can:
- Add new subjects by creating JSON files in `config/subjects/`
- Customize difficulty strings, output formats, and prompts per subject
- Enable/disable subjects without modifying code

### 2. Question Generation
- Describe a topic or paste example questions
- Upload reference materials (TXT, PDF, Markdown)
- Optionally override language
- Get back structured questions with answers and explanations

### 3. Session Management
- All generated questionnaires are saved automatically
- View history in the sidebar
- Load previous sessions
- Generate additional questions on any topic
- Delete sessions when done

### 4. Interactive Learning
- Expandable question cards
- Ask follow-up questions about any question
- Multi-turn conversations with AI tutor
- Questions answered in context

---

## Adding a New Subject

### Example: Chemistry

1. **Create the config file** at `config/subjects/chemistry.json`:

```json
{
  "name": "Chemistry",
  "id": "chemistry",
  "order": 2,
  "enabled": true,
  "difficulty_string": "Advanced secondary level",
  "language": "English",
  "output_format": "markdown",
  "system_prompt_base": "You are an expert chemistry educator. Generate original, conceptually clear practice questions on chemical concepts, reactions, and laboratory procedures. Ensure questions are rigorous and match advanced secondary school level.",
  "question_count_default": 5
}
```

2. **Reload the app** — your new subject appears in the dropdown

### Configuration Fields Explained

| Field | Purpose |
|-------|---------|
| `name` | Display name in subject selector |
| `id` | Unique identifier (lowercase, no spaces) |
| `order` | Sort order in dropdown (1, 2, 3...) |
| `enabled` | Show in dropdown (true/false) |
| `difficulty_string` | Difficulty level text (included in AI prompts) |
| `language` | Default language for questions |
| `output_format` | `latex` (math), `markdown` (formatted), or `plain` (text) |
| `system_prompt_base` | Custom AI system prompt for this subject |
| `question_count_default` | Default questions to generate |

---

## Using Output Formats

### LaTeX (`output_format: "latex"`)
Best for mathematics. Renders with MathJax:
- Fractions: `\frac{a}{b}`
- Roots: `\sqrt{x}`, `\sqrt[3]{x}`
- Powers: `a^{2x}`, `e^{-t}`
- Operators: `\cdot`, `\div`, `\neq`, `\pm`

### Markdown (`output_format: "markdown"`)
Best for subjects with formatting, code, or diagrams:
- Lists and bullets
- Code blocks with syntax highlighting
- Tables
- Emphasis and headings

### Plain (`output_format: "plain"`)
Simple text, no special formatting.

---

## API Integration Details

### Question Generation Request

```json
{
  "subject": "mathematics",
  "topic": "user provided topic description",
  "difficulty": "Austrian Matura level",
  "language": "English",
  "output_format": "latex",
  "question_count": 5,
  "format": "json"
}
```

### Response Format

```json
{
  "questions": [
    {
      "question": "Question text",
      "answer": "Answer text",
      "explanation": "Detailed explanation"
    }
  ]
}
```

---

## Session Storage

Sessions are saved as JSON files in `./sessions/`. Each contains:

```json
{
  "session_id": "unique-uuid",
  "subject": "mathematics",
  "topic": "Topic description",
  "created_at": "2024-01-15T10:30:00",
  "questions": [
    {
      "id": "q_uuid",
      "question": "Question text",
      "answer": "Answer text",
      "explanation": "Explanation text"
    }
  ]
}
```

You can manually edit these files or delete them to remove sessions.

---

## Troubleshooting

### "DEEPSEEK_API_KEY environment variable not set"
- Make sure your `.env` file has `DEEPSEEK_API_KEY=your_actual_key`
- Or run: `export DEEPSEEK_API_KEY=your_actual_key` before `streamlit run app.py`

### "No module named 'streamlit'"
- Install dependencies: `pip install -r requirements.txt`

### PDF upload fails
- Some PDFs have complex formatting. Try converting to TXT first.
- Use a simpler PDF or paste text directly.

### Questions look wrong
- Check the subject's `output_format` setting
- Verify your prompt is clear
- Check that `difficulty_string` matches what you want

### App won't start
- Verify Python 3.8+ is installed
- Check that `config/subjects/` directory exists
- Make sure all Python files are in the root directory

---

## Performance Tips

- Smaller prompts generate faster (~10-30 seconds)
- Avoid very large file uploads
- Questions are generated one batch at a time
- DeepSeek API has rate limits; space out large batches

---

## Development

### Running Tests
Currently, there are no automated tests. Manual testing recommended.

### Extending the App
To modify the UI or add features:
1. Edit `app.py` for UI changes
2. Edit `api_client.py` for API behavior
3. Restart the app: `streamlit run app.py`

### Adding Logging
To debug API calls, edit `api_client.py` and add print statements before the API request.

---

## Support

For issues or questions:
1. Check the [README.md](README.md) for full feature documentation
2. Verify your API key is valid
3. Check that config files are properly formatted JSON
4. Review error messages — they're usually quite specific

---

## Next Steps

1. ✅ Install requirements: `pip install -r requirements.txt`
2. ✅ Get DeepSeek API key and set it in `.env`
3. ✅ Run: `streamlit run app.py`
4. ✅ Generate your first questionnaire
5. ✅ (Optional) Add new subjects via config files
