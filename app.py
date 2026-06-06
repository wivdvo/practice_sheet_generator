import streamlit as st
from pathlib import Path
import json
from datetime import datetime
from uuid import uuid4

from subject_loader import load_subjects, get_subject, get_default_subject
from session_manager import save_session, load_session, list_sessions, delete_session, append_questions_to_session
from api_client import generate_questions, get_followup_response

# Page configuration
st.set_page_config(
    page_title="Study Question Generator",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for DM Forest design system
def apply_custom_css():
    st.markdown("""
    <style>
    :root {
        --bg: #f5f3ef;
        --surface: #ffffff;
        --accent: #2d5016;
        --accent-light: #edf3e8;
        --answer-bg: #f0f7eb;
        --text: #1a1a1a;
        --text-muted: #6b6560;
        --border: #e2ddd6;
    }

    * {
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    h1, h2, h3 {
        font-family: 'DM Serif Display', serif;
        color: var(--accent);
    }

    .stApp {
        background: var(--bg);
    }

    .question-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }

    .answer-section {
        background: var(--answer-bg);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1rem;
        margin-top: 0.75rem;
    }

    .difficulty-badge {
        background: var(--accent-light);
        color: var(--accent);
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-size: 0.9rem;
        margin: 0.5rem 0;
        display: inline-block;
    }

    .session-item {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 0.75rem;
        margin-bottom: 0.5rem;
        cursor: pointer;
    }

    .session-item:hover {
        background: var(--accent-light);
    }

    .stButton > button {
        background: var(--accent);
        color: white;
        border-radius: 8px;
    }

    .stButton > button:hover {
        background: #1f3f0f;
    }
    </style>
    """, unsafe_allow_html=True)

apply_custom_css()

# Initialize session state
if "current_session" not in st.session_state:
    st.session_state.current_session = None
if "conversations" not in st.session_state:
    st.session_state.conversations = {}

def render_question_card(question_data, question_index, question_id):
    """Render a single question card with expandable answer and explanation."""
    with st.container(border=True):
        col1, col2 = st.columns([0.9, 0.1])

        with col1:
            st.write(f"**Question {question_index}**")
            # Render question based on output format
            subject = get_subject(st.session_state.current_session["subject"])
            output_format = subject.get("output_format", "latex")

            if output_format == "latex":
                st.latex(question_data["question"])
            elif output_format == "markdown":
                st.markdown(question_data["question"])
            else:
                st.text(question_data["question"])

        # Expandable answer section
        with st.expander("✓ Answer", expanded=False):
            if output_format == "latex":
                st.latex(question_data["answer"])
            elif output_format == "markdown":
                st.markdown(question_data["answer"])
            else:
                st.text(question_data["answer"])

            # Expandable explanation
            with st.expander("📖 Explanation", expanded=False):
                st.markdown(question_data["explanation"])

            # Follow-up conversation
            st.write("---")
            st.write("**Ask AI About This Question**")

            # Conversation history for this question
            if question_id not in st.session_state.conversations:
                st.session_state.conversations[question_id] = []

            # Display conversation history
            for msg in st.session_state.conversations[question_id]:
                if msg["role"] == "user":
                    st.write(f"**You:** {msg['content']}")
                else:
                    st.write(f"**Tutor:** {msg['content']}")

            # User input for follow-up
            follow_up = st.text_input(
                "Your follow-up question:",
                key=f"followup_{question_id}",
                placeholder="Ask for clarification or request additional explanation..."
            )

            if follow_up:
                try:
                    with st.spinner("Thinking..."):
                        response = get_followup_response(
                            question_data["question"],
                            question_data["answer"],
                            question_data["explanation"],
                            follow_up,
                            st.session_state.conversations[question_id]
                        )

                    # Add to conversation history
                    st.session_state.conversations[question_id].append(
                        {"role": "user", "content": follow_up}
                    )
                    st.session_state.conversations[question_id].append(
                        {"role": "assistant", "content": response}
                    )

                    st.rerun()
                except Exception as e:
                    st.error(f"Error getting response: {str(e)}")

def render_session_view(session):
    """Render the main view for a loaded session."""
    st.title(f"📚 {session['topic']}")

    subject = get_subject(session["subject"])
    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Subject:** {subject['name']}")
    with col2:
        created = datetime.fromisoformat(session["created_at"])
        st.write(f"**Created:** {created.strftime('%Y-%m-%d %H:%M')}")

    st.write("---")

    # Display difficulty string
    st.markdown(f"<div class='difficulty-badge'>Difficulty: {subject['difficulty_string']}</div>",
                unsafe_allow_html=True)

    # Render all questions
    for idx, question in enumerate(session["questions"], 1):
        question_id = question.get("id", f"q_{idx}_{session['session_id']}")
        render_question_card(question, idx, question_id)

    # Generate more questions section
    st.write("---")
    st.write("### 🔄 Generate More Questions")

    col1, col2 = st.columns([2, 1])
    with col1:
        modifier = st.text_input(
            "Modify generation criteria (optional):",
            placeholder='e.g., "only harder ones", "focus on integration", "add word problems"'
        )
    with col2:
        if st.button("Generate More", key="generate_more"):
            try:
                with st.spinner("Generating more questions..."):
                    prompt = session["topic"]
                    if modifier:
                        prompt += f"\n\nAdditional criteria: {modifier}"

                    result = generate_questions(
                        subject=session["subject"],
                        topic=prompt,
                        difficulty=subject["difficulty_string"],
                        language=session.get("language", subject.get("language", "English")),
                        output_format=subject.get("output_format", "latex"),
                        system_prompt_base=subject["system_prompt_base"],
                        question_count=subject.get("question_count_default", 5)
                    )

                    # Add question IDs if missing
                    for q in result.get("questions", []):
                        if "id" not in q:
                            q["id"] = str(uuid4())

                    append_questions_to_session(session["session_id"], result.get("questions", []))
                    st.success(f"Added {len(result.get('questions', []))} more questions!")
                    st.rerun()
            except Exception as e:
                st.error(f"Error generating questions: {str(e)}")

    # Delete session button
    st.write("---")
    if st.button("🗑️ Delete This Session", key="delete_session"):
        delete_session(session["session_id"])
        st.session_state.current_session = None
        st.rerun()

def render_main_view():
    """Render the main generation interface."""
    st.title("📚 Study Question Generator")

    with st.form("generation_form", clear_on_submit=False):
        # Subject selector
        subjects = load_subjects()
        subject_names = [(sid, s["name"]) for sid, s in subjects.items()]
        default_subject = get_default_subject()

        subject_id = st.selectbox(
            "Select Subject",
            options=[s[0] for s in subject_names],
            format_func=lambda x: next(s[1] for s in subject_names if s[0] == x),
            index=[s[0] for s in subject_names].index(default_subject) if default_subject in [s[0] for s in subject_names] else 0,
            key="subject_selector"
        )

        # Display difficulty string
        subject = subjects.get(subject_id)
        if subject:
            st.markdown(f"<div class='difficulty-badge'>Difficulty: {subject['difficulty_string']}</div>",
                        unsafe_allow_html=True)

        # Prompt input
        prompt = st.text_area(
            "Describe the topic, learning goals, or paste example questions",
            placeholder="e.g., 'Integration by parts', 'Quadratic functions and parabolas', or paste sample questions...",
            height=150,
            key="prompt_input"
        )

        # File uploader
        uploaded_file = st.file_uploader(
            "Upload reference material (optional)",
            type=["txt", "pdf", "md"],
            key="file_uploader"
        )

        file_content = None
        if uploaded_file:
            if uploaded_file.type == "application/pdf":
                try:
                    import PyPDF2
                    pdf_reader = PyPDF2.PdfReader(uploaded_file)
                    file_content = "\n".join([page.extract_text() for page in pdf_reader.pages])
                    st.write(f"**File:** {uploaded_file.name} ({len(file_content)} chars)")
                except Exception as e:
                    st.warning(f"Could not read PDF: {e}. Try a .txt file instead.")
            else:
                file_content = uploaded_file.read().decode("utf-8")
                st.write(f"**File:** {uploaded_file.name} ({uploaded_file.size} bytes)")

        # Language override
        default_lang = subject.get("language", "English") if subject else "English"
        language = st.text_input(
            "Language override (optional)",
            placeholder=f"Leave empty to use: {default_lang}",
            key="language_input"
        )
        if not language:
            language = default_lang

        # Generate button
        col1, col2 = st.columns([1, 4])
        with col1:
            submit = st.form_submit_button(
                "🚀 Generate Questions",
                disabled=not prompt,
                use_container_width=True
            )

        if submit:
            if not prompt:
                st.error("Please provide a topic or prompt")
            else:
                try:
                    with st.spinner("Generating questions... This may take a moment."):
                        result = generate_questions(
                            subject=subject_id,
                            topic=prompt,
                            difficulty=subject["difficulty_string"],
                            language=language,
                            output_format=subject.get("output_format", "latex"),
                            system_prompt_base=subject["system_prompt_base"],
                            question_count=subject.get("question_count_default", 5),
                            file_content=file_content
                        )

                        # Add question IDs
                        for q in result.get("questions", []):
                            if "id" not in q:
                                q["id"] = str(uuid4())

                        # Save session
                        session_id = save_session(
                            subject=subject_id,
                            topic=prompt.split('\n')[0][:100],  # Use first line as topic
                            questions=result.get("questions", [])
                        )

                        # Load and display the session
                        st.session_state.current_session = load_session(session_id)
                        st.success(f"Generated {len(result.get('questions', []))} questions!")
                        st.rerun()

                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Sidebar for session history
with st.sidebar:
    st.title("📖 Session History")

    sessions = list_sessions()

    if sessions:
        for session_info in sessions:
            if st.button(
                f"📄 {session_info['topic']}\n*{session_info['subject']}*\n{session_info['created_at'][:10]}",
                key=f"session_{session_info['id']}"
            ):
                st.session_state.current_session = load_session(session_info["id"])
                st.rerun()
    else:
        st.write("No sessions yet. Generate one to get started!")

    st.write("---")
    st.write("**How to add subjects:**")
    st.code(
        """Create ./config/subjects/name.json with:
{
  "name": "Subject Name",
  "id": "subject_id",
  "order": 2,
  "enabled": true,
  "difficulty_string": "Description",
  "language": "English",
  "output_format": "latex",
  "system_prompt_base": "...",
  "question_count_default": 5
}""",
        language="json"
    )

# Main content area
if st.session_state.current_session:
    render_session_view(st.session_state.current_session)
else:
    render_main_view()
