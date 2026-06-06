import re

import streamlit as st

from tools.api import build_followup_messages, stream_followup
from tools.dev_mode import is_dev_mode, show_messages_preview, update_reasoning_display


def render_content(text: str, output_format: str) -> None:
    if output_format == "latex":
        parts = re.split(r'\$\$(.*?)\$\$', text, flags=re.DOTALL)
        for i, part in enumerate(parts):
            if i % 2 == 0:
                if part.strip():
                    st.markdown(part)
            else:
                st.latex(part.strip())
    elif output_format == "markdown":
        st.markdown(text)
    else:
        st.write(text)


def render_question_card(q: dict, idx: int, output_format: str, session_id: str, subject_name: str = "", difficulty: str = "") -> None:
    q_id = q.get("id", str(idx))

    st.markdown(f"**{idx + 1}.**")
    render_content(q.get("question", ""), output_format)

    with st.expander("Answer"):
        render_content(q.get("answer", ""), output_format)
        if st.checkbox("Explanation", key=f"exp_{session_id}_{q_id}"):
            st.divider()
            render_content(q.get("explanation", ""), output_format)

    conv_vis_key = f"conv_vis_{session_id}_{q_id}"
    if st.button("Ask AI", key=f"ask_{session_id}_{q_id}"):
        st.session_state[conv_vis_key] = not st.session_state.get(conv_vis_key, False)

    if st.session_state.get(conv_vis_key, False):
        render_conversation(q, session_id, q_id, output_format, subject_name, difficulty)

    st.divider()


def render_conversation(q: dict, session_id: str, q_id: str, output_format: str = "plain", subject_name: str = "", difficulty: str = "") -> None:
    conv_key = f"conv_{session_id}_{q_id}"
    counter_key = f"conv_ctr_{session_id}_{q_id}"

    st.session_state.setdefault(conv_key, [])
    st.session_state.setdefault(counter_key, 0)

    st.markdown("**AI Tutor**")

    for msg in st.session_state[conv_key]:
        if msg["role"] == "user":
            st.markdown(
                f'<div class="conv-user-msg">🧑 {msg["content"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="conv-ai-msg">🤖 {msg["content"]}</div>',
                unsafe_allow_html=True,
            )

    counter = st.session_state[counter_key]
    col1, col2 = st.columns([5, 1])
    with col1:
        user_input = st.text_input(
            "Ask:",
            key=f"conv_input_{session_id}_{q_id}_{counter}",
            label_visibility="collapsed",
            placeholder="Ask a follow-up question…",
        )
    with col2:
        send = st.button("Send", key=f"conv_send_{session_id}_{q_id}_{counter}")

    if send and user_input.strip():
        history = list(st.session_state[conv_key])
        system, messages = build_followup_messages(q, history, user_input.strip(), output_format, subject_name, difficulty)

        if is_dev_mode():
            show_messages_preview(system, messages)

        st.session_state[conv_key].append({"role": "user", "content": user_input.strip()})
        model = st.session_state.get("active_model", "deepseek-chat")

        response_text = ""
        try:
            with st.status("Thinking…", expanded=True) as status:
                r_box = st.empty()
                reasoning_acc = ""
                for kind, chunk in stream_followup(system, messages, model):
                    if kind == "reasoning":
                        reasoning_acc += chunk
                        update_reasoning_display(r_box, reasoning_acc)
                    else:
                        response_text += chunk
                status.update(label="Done", state="complete")
        except Exception as e:
            response_text = f"Error: {e}"

        st.session_state[conv_key].append({"role": "assistant", "content": response_text})
        st.session_state[counter_key] += 1
        st.rerun()
