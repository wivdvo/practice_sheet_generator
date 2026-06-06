import streamlit as st


def is_dev_mode() -> bool:
    return st.session_state.get("dev_mode", False)


def show_prompt_preview(system: str, user_content: str) -> None:
    with st.expander("🛠 Prompt sent to API", expanded=True):
        st.markdown("**System prompt**")
        st.code(system, language="text")
        st.markdown("**User message**")
        st.code(user_content, language="text")


def show_messages_preview(system: str, messages: list[dict]) -> None:
    with st.expander("🛠 Messages sent to API", expanded=True):
        st.markdown("**System prompt**")
        st.code(system, language="text")
        for m in messages:
            st.markdown(f"**{m['role'].title()}**")
            st.code(m["content"], language="text")


def update_reasoning_display(placeholder, reasoning_text: str) -> None:
    """Live-update a placeholder with the tail of the model's reasoning stream."""
    preview = reasoning_text[-500:] if len(reasoning_text) > 500 else reasoning_text
    placeholder.markdown(
        f'<div class="dev-reasoning">💭 {preview}</div>',
        unsafe_allow_html=True,
    )
