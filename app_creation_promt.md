# Streamlit Study App — Complete Specification

## Overview
Build an interactive study question generator application using Streamlit and the DeepSeek API. The app generates practice questionnaires with expandable questions, answers, and explanations. Users can generate sessions, save them persistently, and engage in AI-assisted learning conversations.

---

## Architecture & Subject System

### Subject Module Design
Design the architecture as a fully extensible, user-customizable subject system:

**Default Subject:**
- **Mathematics** — included by default with pre-configured settings

**User-Defined Subjects:**
- Users can add new subjects at any time by creating subject configuration files in `./config/subjects/`
- The app dynamically loads all subjects from the config directory on startup
- No code changes required to add new subjects
Each subject configuration includes:
- Custom system prompts for question generation
- Subject-specific formatting rules
- **Difficulty Level String**: A subject-specific text string (e.g., "Austrian Matura level" for Math) that is automatically included in the generation prompt. This string is stored in the subject configuration JSON file and can be customized per subject.
- **Language Setting**: A configurable language/locale setting (stored per subject in config JSONs) that overrides any language specifications in user-provided examples
- Quality validation rules
- Metadata (name, display order, enabled/disabled flag)

Keep the subject configuration modular so adding new subjects requires only creating a new config JSON file with subject-specific prompts, validators, difficulty strings, and language defaults. No core logic changes needed.

### Subject Configuration Files
Store each subject's configuration in a JSON file in `./config/subjects/` directory. The app loads all `.json` files from this directory on startup.

**Example: Mathematics (Default)**
File: `./config/subjects/mathematics.json`
```json
{
  "name": "Mathematics",
  "id": "mathematics",
  "order": 1,
  "enabled": true,
  "difficulty_string": "Austrian Matura level",
  "language": "English",
  "output_format": "latex",
  "system_prompt_base": "You are an expert mathematics educator. Generate original, high-quality practice questions...",
  "question_count_default": 5
}
```

**Example: User-Added Subject**
File: `./config/subjects/physics.json`
```json
{
  "name": "Physics",
  "id": "physics",
  "order": 2,
  "enabled": true,
  "difficulty_string": "Upper secondary education level",
  "language": "English",
  "output_format": "markdown",
  "system_prompt_base": "You are an expert physics educator. Generate original, conceptually rigorous physics questions...",
  "question_count_default": 5
}
```

The app automatically injects the difficulty string and language into generation prompts for any subject.

---

## User Interface Structure

### Homepage / Main View

1. **Subject Selector**
   - Dropdown menu populated dynamically from all enabled subjects in `./config/subjects/` directory
   - Subjects are ordered by the `order` field in their config JSON
   - "Mathematics" is the default/initial selection
   - Users can add new subjects by creating new subject configuration files (no restart required — reload the app to see new subjects)
   - **Difficulty Level Display**: Below the subject selector, display the selected subject's difficulty string (e.g., "Difficulty: Austrian Matura level") which is automatically pulled from its config JSON

2. **Prompt Input**
   - **Text Box**: Large text input field for user prompt
   - Placeholder text: "Describe the topic, learning goals, or paste example questions to match difficulty level"
   - User can type topic descriptions, paste example questions, or provide custom instructions
   
3. **File Uploader**
   - Optional file upload control below the text box
   - Accept file formats: `.txt`, `.pdf`, `.md` (plain text or markdown files)
   - Allows users to upload documents containing example questions or reference material
   - File content is appended to the prompt before sending to API
   - Show file name and size after upload

4. **Language Override** (Optional)
   - Optional dropdown or text field to override the subject's default language
   - Defaults to the language specified in the subject's config JSON
   - If specified, this language is included in the API request to ensure questions are generated in the desired language

5. **Generation Button**
   - Submit button to generate questionnaire from the combined prompt, uploaded file content, subject, and difficulty
   - Show loading state while API is processing
   - Button is disabled until at least the text prompt or file is provided

---

## Session Management & Persistence

### Data Storage
- Save generated questionnaires as JSON files in a local directory (e.g., `./sessions/`)
- Each session file contains an array of question objects with structure:
  ```json
  {
    "session_id": "uuid",
    "subject": "mathematics",
    "topic": "string describing the topic",
    "created_at": "ISO timestamp",
    "questions": [
      {
        "id": "unique_id",
        "question": "LaTeX formatted question text",
        "answer": "LaTeX formatted answer",
        "explanation": "detailed explanation text"
      }
    ]
  }
  ```

### Sidebar History
- Display all previously generated questionnaires in the Streamlit sidebar
- Show session name/topic and creation date
- Clicking a session loads and displays it
- Each open session shows a **Delete Button** (not in sidebar; positioned in the main view when a session is active)

---

## Questionnaire UI & Interactions

### Question Display Component
Each question is rendered as an interactive expandable card. Rendering format depends on the subject's `output_format` configuration:

1. **Question Display** (Always Visible)
   - Display question text in the format specified by the subject's `output_format` field:
     - **For `latex` format** (e.g., Mathematics): Use Streamlit's `st.latex()` for display math or custom rendering with MathJax
     - **For `markdown` format** (e.g., Physics): Use `st.markdown()` for formatted text
     - **For `plain` format**: Display as plain text with minimal formatting
   - Font/styling follows the "DM Forest" design system (see Design Standards below)
   - Include a downward chevron indicator showing the component is expandable

2. **Expandable Answer Section**
   - Click to reveal the answer
   - Answer is displayed in the subject's configured `output_format`:
     - **LaTeX**: Rendered via `st.latex()` or MathJax
     - **Markdown**: Rendered via `st.markdown()`
     - **Plain**: Displayed as plain text
   - Include a small "ANSWER" label with checkmark aesthetic
   - Has its own nested expansion control for the explanation

3. **Expandable Explanation Section**
   - Click within the expanded answer area to reveal detailed explanation
   - Explanation is plain text or structured markdown (independent of subject's output format)
   - Provides conceptual understanding, solution steps, or relevant principles

### Follow-up Conversation Per Question
- **"Ask AI About This Question"** button below each question's explanation section
- Clicking opens a conversation interface specific to that question
- System prompt: Provide pedagogical follow-up assistance using the question context (question text, answer, explanation)
- Display multi-turn conversation history below the question UI
- Allow user to send additional questions or request clarification
- Each message is sent to DeepSeek API with context: system prompt + question + answer + explanation + conversation history

### Generate More Questions Feature
Appear at the end of each questionnaire:

1. **Simple Regeneration Button**
   - "Generate More Questions" button
   - Generates additional questions for the same topic/difficulty

2. **Advanced Options**
   - Expandable section with a text input: "Modify generation criteria"
   - Examples of user input: "only harder ones", "focus on integration", "add word problems"
   - This modifier is appended to the original prompt when regenerating
   - New questions are added to the current session

---

## API Integration

### DeepSeek API — Question Generation

**Critical Constraint:** The AI must return **structured JSON only**, never HTML or UI markup.

**Request Format:**
```json
{
  "subject": "mathematics",
  "topic": "user provided topic description + file content (if uploaded)",
  "difficulty": "difficulty string from subject config (e.g., 'Austrian Matura level')",
  "language": "language override or subject default (e.g., 'English')",
  "output_format": "output format from subject config (e.g., 'latex', 'markdown', 'plain')",
  "question_count": 5,
  "format": "json"
}
```

**Response Format (JSON):**
```json
{
  "questions": [
    {
      "question": "LaTeX formatted question text",
      "answer": "LaTeX formatted answer",
      "explanation": "detailed explanation"
    }
  ]
}
```

The AI should:
- Use the difficulty string provided (e.g., "Austrian Matura level") to calibrate question complexity
- Generate questions in the specified language (overriding any language in provided examples)
- Respect the specified `output_format` when generating questions:
  - **For `latex` format**: Use proper LaTeX notation for mathematical expressions (e.g., `\frac{a}{b}`, `\sqrt{x}`, `a^{2x}`)
  - **For `markdown` format**: Use markdown formatting with proper syntax
  - **For `plain` format**: Generate plain text without special formatting
- Analyze user examples (if provided) to extract additional context while respecting the explicit difficulty, language, and format settings
- Generate **new, original questions** at the specified difficulty level
- Ensure correctness (mathematical correctness for math, factual accuracy for all subjects) — critical requirement
- Write explanations that build understanding
- If a file was uploaded, treat it as reference/context material but do not directly copy questions from it

### DeepSeek API — Follow-up Conversations

System prompt structure:
```
You are a patient tutor helping a student understand a specific question.

The student is working on this question:
[QUESTION]

The official answer is:
[ANSWER]

The explanation provided was:
[EXPLANATION]

Help the student by answering their follow-up questions clearly and pedagogically.
```

User sends natural language follow-ups; the API responds in the conversation stream.

---

## Design Standards

The app adopts the "DM Forest" design system from the static HTML specification:

### Typography
- **DM Serif Display**: Page titles/section headers
- **DM Mono**: Labels, question numbers, inline math/code, UI metadata
- **DM Sans**: Body text and standard UI copy

### Color Palette
- **Background**: `#f5f3ef` (warm off-white)
- **Surface**: `#ffffff` (cards, panels)
- **Accent**: `#2d5016` (forest green for headings, badges)
- **Accent Light**: `#edf3e8` (light green tint for backgrounds)
- **Answer Background**: `#f0f7eb` (revealed section background)
- **Text**: `#1a1a1a` (primary), `#6b6560` (secondary/muted)
- **Border**: `#e2ddd6` (subtle card borders)

### Layout & Components
- Max content width: 760px, centered
- Padding: 2rem horizontal on larger screens, 1rem on mobile
- Card styling: `border-radius: 12px`, 1px border, subtle shadow
- Expandable sections use visual chevron indicators with smooth transitions

### Interactive Elements
- Clickable cards/rows: cursor changes on hover, subtle background shift
- Revealed sections: light green background with matching border
- Micro-animations: smooth transitions for expandable states (~0.15-0.25s)
- No heavy shadows, gradients, or overly rounded corners

---

## Quality Standards

### Mathematical Correctness
- **Austrian Matura Level**: All generated questions must match the difficulty and rigor of Austria's upper secondary final examination
- If user provides example questions, match their conceptual complexity, scope, and mathematical maturity
- Verify all answers and explanations are mathematically sound before displaying to user
- Use formal mathematical notation and terminology appropriate to the level

### Format-Specific Requirements
- **For subjects with `output_format: "latex"`** (e.g., Mathematics):
  - Use proper LaTeX syntax for all mathematical expressions
  - Fractions: `\frac{a}{b}` not `a/b`
  - Roots: `\sqrt{x}`, `\sqrt[3]{x}` not Unicode approximations
  - Exponents: `a^{2x}`, `b^{-\frac{1}{3}}` with proper grouping
  - Operations: `\cdot` (multiply), `\div` (divide), `\neq` (not equal), etc.
  - Inline math in questions/answers should render cleanly with MathJax
- **For subjects with `output_format: "markdown"`**: Use proper markdown syntax with appropriate code blocks, lists, and formatting
- **For subjects with `output_format: "plain"`**: Use clear, plain text with minimal special formatting

### User Experience
- Questions should be self-contained and clear without external context
- Explanations should build conceptual understanding, not just show steps
- Follow-up conversation should feel tutoring-like and patient
- Sessions should persist reliably; users expect their work to be saved

---

## Implementation Notes

### Subject Configuration Loading
- On app startup, scan `./config/subjects/` directory for all `.json` files
- Parse each JSON file as a subject configuration
- Sort subjects by the `order` field
- Skip or visually disable subjects where `enabled: false`
- Cache subject list in `st.session_state` to avoid re-reading on every interaction
- Provide clear error messages if a subject config file is malformed

### Adding New Subjects (User Workflow)
Users can add new subjects by:
1. Creating a new JSON file in `./config/subjects/` (e.g., `./config/subjects/chemistry.json`)
2. Populating it with the required fields:
   - `name`: Display name for the subject
   - `id`: Unique identifier (lowercase, no spaces)
   - `order`: Numerical order for subject selector display
   - `enabled`: Boolean to enable/disable the subject
   - `difficulty_string`: Text description of difficulty level to include in prompts
   - `language`: Default language for generated content
   - `output_format`: Format for question/answer output (`"latex"`, `"markdown"`, or `"plain"`)
   - `system_prompt_base`: Base system prompt for the AI
   - `question_count_default`: Default number of questions to generate
3. Reloading/restarting the app to see the new subject in the selector

Consider adding a help section in the app (e.g., in the sidebar) that explains this process and provides a template subject config file.

### General Implementation
- Use Streamlit's built-in components (`st.expander()`, `st.selectbox()`, `st.text_area()`, `st.file_uploader()`, etc.) for the UI
- Manage state with `st.session_state` for multi-turn conversations and UI state
- Store sessions as JSON in the working directory; load on app startup
- **Output Format Rendering**: Based on the subject's `output_format` field:
  - For `"latex"`: Use `st.latex()` for display math or custom markdown with LaTeX delimiters and MathJax
  - For `"markdown"`: Use `st.markdown()` for formatted content
  - For `"plain"`: Use `st.text()` or plain `st.write()` without special rendering
- Handle API rate limiting and errors gracefully; show user-friendly error messages
- Keep the subject architecture modular: avoid hardcoding subject-specific logic in core components; all subject customization should live in config JSONs


### Use pyinvoke for easy setup and execution