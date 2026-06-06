import uuid
from datetime import datetime

import streamlit as st
from openai import APIError
from streamlit_paste_button import paste_image_button

from tools.api import build_generation_messages, parse_questions, stream_generate
from tools.config import MODELS
from tools.data import extract_image_text, extract_text, is_image, load_sessions, save_session
from tools.dev_mode import is_dev_mode, show_prompt_preview, update_reasoning_display


def render_generation_ui() -> None:
    st.markdown("# Study Question Generator")
    st.markdown("Generate practice questionnaires tailored to your subject and difficulty level.")
    st.divider()

    subjects = st.session_state.subjects
    if not subjects:
        st.error(
            "No subject configurations found in `./subjects/`. "
            "Please create at least one subject config JSON and reload."
        )
        st.stop()

    model_label = st.selectbox("Model", list(MODELS.keys()), key="model_select") or list(MODELS.keys())[0]
    model = MODELS[model_label]
    st.session_state.active_model = model

    subject_names = [s["name"] for s in subjects]
    selected_name = st.selectbox("Subject", subject_names, key="subject_select")
    selected = next(s for s in subjects if s["name"] == selected_name)

    difficulty = st.text_input(
        "Difficulty",
        value=selected.get("difficulty_string", ""),
        key="difficulty_input",
        help="Overrides the subject's default difficulty string for this session.",
    )

    default_lang = selected.get("language", "English")
    language = st.text_input(
        "Language",
        value=default_lang,
        key="lang_input",
        help=f"Subject default: {default_lang}. Override here if needed.",
    )

    topic = st.text_area(
        "Topic / Instructions",
        height=120,
        key="topic_input",
        placeholder="Describe the topic, learning goals, or paste example questions to match difficulty level",
    )

    uploaded = st.file_uploader(
        "Upload reference material (optional)",
        type=["txt", "pdf", "md", "png", "jpg", "jpeg", "gif", "webp"],
        key="file_upload",
        help="Reference material or an image. Supported: .txt, .pdf, .md, .png, .jpg, .jpeg, .gif, .webp",
    )
    file_content: str | None = None
    if uploaded:
        size_kb = len(uploaded.getvalue()) / 1024
        st.caption(f"📎 {uploaded.name} ({size_kb:.1f} KB)")
        try:
            if is_image(uploaded):
                file_content = extract_image_text(uploaded)
                st.caption(f"Extracted {len(file_content)} characters via OCR")
            else:
                file_content = extract_text(uploaded)
        except Exception as e:
            st.warning(f"Could not read file: {e}")

    paste_result = paste_image_button("Paste image from clipboard", key="paste_image")
    if paste_result.image_data is not None:
        st.image(paste_result.image_data, caption="Pasted image", width=300)
        try:
            file_content = extract_image_text(paste_result.image_data)
            st.caption(f"Extracted {len(file_content)} characters via OCR")
        except Exception as e:
            st.warning(f"Could not read pasted image: {e}")

    can_generate = bool(topic.strip()) or file_content is not None

    system, user_content = build_generation_messages(
        selected,
        topic,
        file_content,
        language or default_lang,
        5,
        difficulty_override=difficulty.strip() or None,
    )

    if is_dev_mode():
        show_prompt_preview(system, user_content)

    if st.button("Generate Questionnaire", type="primary", disabled=not can_generate):

        try:
            content_acc = ""
            reasoning_acc = ""
            with st.status("Generating questions…", expanded=True) as status:
                r_box = st.empty()
                for kind, chunk in stream_generate(system, user_content, model):
                    if kind == "reasoning":
                        reasoning_acc += chunk
                        update_reasoning_display(r_box, reasoning_acc)
                    else:
                        content_acc += chunk
                status.update(label="Questions ready!", state="complete")

            questions = parse_questions(content_acc)
        except APIError as e:
            st.error(f"API error: {e.message}")
            return
        except Exception as e:
            st.error(f"Error: {e}")
            return

        if not questions:
            st.error("No questions returned. Try a different prompt.")
            return

        if reasoning_acc and is_dev_mode():
            with st.expander("🧠 Full model reasoning"):
                st.markdown(reasoning_acc)

        topic_label = topic.strip() or (uploaded.name if uploaded else "Practice Session")
        session = {
            "session_id": str(uuid.uuid4()),
            "subject": selected["id"],
            "topic": topic_label,
            "language": language or default_lang,
            "created_at": datetime.now().isoformat(),
            "questions": questions,
        }
        save_session(session)
        st.session_state.sessions_list = load_sessions()
        st.session_state.active_session_id = session["session_id"]
        st.rerun()
