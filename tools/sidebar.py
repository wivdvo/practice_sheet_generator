import streamlit as st


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown("## Study Sessions")

        if st.button("＋ New Session", use_container_width=True):
            st.session_state.active_session_id = None
            st.rerun()

        st.session_state.dev_mode = st.toggle(
            "🛠 Dev mode",
            value=st.session_state.get("dev_mode", False),
            help="Show prompts and reasoning before/during API calls",
        )

        st.divider()

        sessions = st.session_state.sessions_list
        if not sessions:
            st.markdown("*No sessions yet. Generate your first questionnaire!*")

        for s in sessions:
            sid = s["session_id"]
            topic = s.get("topic", "Untitled")
            if len(topic) > 38:
                topic = topic[:35] + "…"
            subject = (s.get("subject") or "").title()
            created = s.get("created_at", "")[:10]
            num_q = len(s.get("questions", []))
            is_active = st.session_state.get("active_session_id") == sid

            if st.button(
                f"{topic}\n{subject} · {created} · {num_q}q",
                key=f"sb_{sid}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state.active_session_id = sid
                st.rerun()

        st.divider()

        with st.expander("ℹ️ Add a new subject"):
            st.markdown("""
Create a `.json` file in `./subjects`:

```json
{
  "name": "Chemistry",
  "id": "chemistry",
  "order": 3,
  "enabled": true,
  "difficulty_string": "Upper secondary level",
  "language": "English",
  "output_format": "markdown",
  "system_prompt_base": "You are an expert chemistry educator...",
  "question_count_default": 5
}
```

Reload the app to pick up the new subject.
""")
