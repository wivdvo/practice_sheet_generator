# Study Question Generator

An interactive Streamlit application for generating practice questionnaires using the DeepSeek API. Features an extensible subject system, persistent session management, and AI-assisted learning conversations.

## Quick Start

### Option 1: Using Invoke (Recommended)

```bash
# First time setup
invoke setup

# Then configure your API key
cp .env.example .env
# Edit .env and add your DEEPSEEK_API_KEY

# Run the app
invoke run
```

### Option 2: Manual Setup

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your DEEPSEEK_API_KEY

# Run the app
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

### Generating Questions

1. Select a subject from the dropdown (default: Mathematics)
2. Enter a topic description, learning goals, or paste example questions
3. (Optional) Upload a reference file (.txt, .pdf, or .md)
4. (Optional) Override the language setting
5. Click "Generate Questions"

### Session Management

- All generated questionnaires are automatically saved in the `./sessions/` directory
- View previous sessions in the sidebar
- Click a session to load and review it
- Generate additional questions on the same topic with optional modifications
- Delete sessions using the delete button at the bottom of each session

### Question Interaction

- Questions are displayed with expandable answers and explanations
- Click "Ask AI About This Question" to start a conversation about that specific question
- Multi-turn conversations are supported with full context preservation

## Adding New Subjects

Create a new JSON file in `./config/subjects/` with the following structure:

```json
{
  "name": "Subject Display Name",
  "id": "subject_id_lowercase",
  "order": 2,
  "enabled": true,
  "difficulty_string": "Difficulty description (e.g., 'Upper secondary level')",
  "language": "English",
  "output_format": "latex|markdown|plain",
  "system_prompt_base": "Expert system prompt for this subject...",
  "question_count_default": 5
}
```

Reload the app to see your new subject in the dropdown.

## Project Structure

```
practice_sheet_generator/
├── app.py                          # Main Streamlit application
├── subject_loader.py               # Subject configuration loading
├── session_manager.py              # Session persistence and management
├── api_client.py                   # DeepSeek API integration
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── config/
│   └── subjects/
│       └── mathematics.json        # Default Mathematics subject
├── sessions/                       # Generated questionnaire storage
└── README.md                       # This file
```

## Features

- **Extensible Subject System**: Add new subjects via JSON config files
- **Multiple Output Formats**: LaTeX, Markdown, and plain text support
- **Persistent Sessions**: All generated questionnaires are saved locally
- **Interactive Questions**: Expandable answers and explanations
- **AI Tutoring**: Ask follow-up questions about any question with context-aware responses
- **Difficulty Customization**: Subject-specific difficulty levels
- **File Uploads**: Reference material support (TXT, PDF, Markdown)
- **Language Override**: Generate content in any language
- **Session Management**: Load, view, extend, and delete sessions

## Design System

The app uses the "DM Forest" design system with:
- Warm off-white background (#f5f3ef)
- Forest green accents (#2d5016)
- Clean card-based layout
- Smooth interactive states
- DM font family (DM Serif Display, DM Sans, DM Mono)

## API Integration

The application uses the DeepSeek API for:
1. **Question Generation**: Structured JSON responses with questions, answers, and explanations
2. **Follow-up Conversations**: Context-aware tutoring responses

All API requests include subject-specific parameters (difficulty, language, output format) to ensure consistent, high-quality results.

## Quality Standards

- Mathematical questions match Austrian Matura level difficulty
- All answers and explanations are verified for correctness
- Questions are original and self-contained
- Output respects specified formatting (LaTeX, Markdown, etc.)
- Explanations build conceptual understanding

## Troubleshooting

### "DEEPSEEK_API_KEY environment variable not set"
Make sure you've set the API key in your `.env` file or environment variable.

### PDF upload fails
Some PDFs may have complex formatting. Try converting to TXT or MD format.

### Questions look incorrect
Check that:
1. The subject's `output_format` is correctly set
2. The `difficulty_string` matches the expected level
3. Your prompt is clear and includes any relevant examples

## Future Enhancements

- Batch question generation with progress tracking
- Export sessions to PDF or other formats
- Question difficulty ratings
- Performance analytics
- Custom evaluation metrics
- Question tagging and categorization
