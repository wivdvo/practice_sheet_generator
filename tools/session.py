import streamlit as st
from openai import APIError

from tools.api import build_generation_messages, parse_questions, stream_generate
from tools.data import delete_session, load_sessions, save_session
from tools.dev_mode import is_dev_mode, show_prompt_preview, update_reasoning_display
from tools.question import render_content, render_question_card


def render_active_session(session: dict) -> None:
    subjects = st.session_state.subjects
    subject_config = next((s for s in subjects if s["id"] == session.get("subject")), None)
    output_format = subject_config.get("output_format", "markdown") if subject_config else "markdown"

    topic_display = session.get("topic", "Practice Session")
    if len(topic_display) > 80:
        topic_display = topic_display[:77] + "…"

    col_title, col_del = st.columns([6, 1], vertical_alignment="bottom")
    with col_title:
        st.markdown(f"## {topic_display}")
        subject_label = subject_config["name"] if subject_config else session.get("subject", "Unknown")
        created = session.get("created_at", "")[:10]
        q_count = len(session.get("questions", []))
        st.markdown(f"*{subject_label} · {created} · {q_count} questions*")
    with col_del:
        if st.button("🗑️ Delete", key=f"del_{session['session_id']}"):
            delete_session(session["session_id"])
            st.session_state.active_session_id = None
            st.session_state.sessions_list = load_sessions()
            st.rerun()

    st.divider()

    questions = session.get("questions", [])
    if not questions:
        st.info("No questions in this session.")
    else:
        subject_name = subject_config["name"] if subject_config else ""
        difficulty = subject_config.get("difficulty_string", "") if subject_config else ""
        for idx, q in enumerate(questions):
            render_question_card(q, idx, output_format, session["session_id"], subject_name, difficulty)

        st.divider()
        render_generate_more(session, subject_config)


def render_generate_more(session: dict, subject_config: dict | None) -> None:
    st.markdown("### Generate More Questions")

    modifier = st.text_input(
        "Modification criteria (optional)",
        key=f"more_mod_{session['session_id']}",
        placeholder="e.g. 'only harder', 'focus on integration', 'add word problems'",
    )

    if subject_config is not None:
        topic = session.get("topic", "")
        if modifier.strip():
            topic += f"\n\nAdditional criteria: {modifier.strip()}"
        language = session.get("language", subject_config.get("language", "English"))
        system, user_content = build_generation_messages(subject_config, topic, None, language, 5)
        if is_dev_mode():
            show_prompt_preview(system, user_content)

    if st.button("Generate More", key=f"more_btn_{session['session_id']}", type="primary"):
        if subject_config is None:
            st.error("Subject configuration not found.")
            return

        topic = session.get("topic", "")
        if modifier.strip():
            topic += f"\n\nAdditional criteria: {modifier.strip()}"
        language = session.get("language", subject_config.get("language", "English"))
        model = st.session_state.get("active_model", "deepseek-chat")
        system, user_content = build_generation_messages(subject_config, topic, None, language, 5)

        try:
            content_acc = ""
            reasoning_acc = ""
            with st.status("Generating…", expanded=True) as status:
                r_box = st.empty()
                for kind, chunk in stream_generate(system, user_content, model):
                    if kind == "reasoning":
                        reasoning_acc += chunk
                        update_reasoning_display(r_box, reasoning_acc)
                    else:
                        content_acc += chunk
                status.update(label="Done!", state="complete")

            new_qs = parse_questions(content_acc)
            session["questions"].extend(new_qs)
            save_session(session)
            for i, s in enumerate(st.session_state.sessions_list):
                if s["session_id"] == session["session_id"]:
                    st.session_state.sessions_list[i] = session
                    break
            st.success(f"Added {len(new_qs)} new question(s)!")
            if reasoning_acc and is_dev_mode():
                with st.expander("🧠 Full model reasoning"):
                    st.markdown(reasoning_acc)
            st.rerun()
        except APIError as e:
            st.error(f"API error: {e.message}")
        except Exception as e:
            st.error(f"Error: {e}")
