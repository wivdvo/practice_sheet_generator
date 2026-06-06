import streamlit as st
from dotenv import load_dotenv

from tools.data import load_sessions, load_subjects
from tools.generation import render_generation_ui
from tools.session import render_active_session
from tools.sidebar import render_sidebar
from tools.styles import CUSTOM_CSS

load_dotenv()


def main():
    st.set_page_config(
        page_title="Study Question Generator",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    st.session_state.setdefault("subjects", load_subjects())
    st.session_state.setdefault("sessions_list", load_sessions())
    st.session_state.setdefault("active_session_id", None)
    st.session_state.setdefault("dev_mode", False)

    render_sidebar()

    active_id = st.session_state.active_session_id
    if active_id:
        session = next(
            (s for s in st.session_state.sessions_list if s["session_id"] == active_id),
            None,
        )
        if session:
            render_active_session(session)
        else:
            st.session_state.active_session_id = None
            st.rerun()
    else:
        render_generation_ui()


if __name__ == "__main__":
    main()
