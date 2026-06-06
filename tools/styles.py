CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:ital,wght@0,400;0,500&family=DM+Sans:ital,wght@0,400;0,500;0,600;1,400&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.main .block-container { max-width: 780px; padding: 2rem 2rem; }
h1, h2 { font-family: 'DM Serif Display', serif !important; color: #2d5016 !important; }
h3, h4 { font-family: 'DM Serif Display', serif !important; color: #1a1a1a !important; }
section[data-testid="stSidebar"] h2 { color: #2d5016 !important; }
section[data-testid="stSidebar"] { user-select: none; -webkit-user-select: none; }
[data-testid="stSidebarResizeHandle"] { user-select: none; -webkit-user-select: none; cursor: col-resize; }
details[data-testid="stExpander"] > summary {
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    color: #2d5016;
}
.stButton > button { border-radius: 8px; font-family: 'DM Sans', sans-serif; }
.stButton > button[kind="primary"] {
    background-color: #2d5016;
    color: #ffffff;
    border: none;
    font-weight: 500;
}
.stButton > button[kind="primary"]:hover { background-color: #3a6820; }
section[data-testid="stSidebar"] .stButton > button {
    text-align: left;
    border-radius: 8px;
    font-size: 0.85rem;
    padding: 0.5rem 0.75rem;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #2d5016;
    color: #ffffff;
    border-color: #2d5016;
}
.conv-user-msg {
    border-radius: 8px;
    padding: 0.5rem 0.75rem;
    margin-bottom: 0.4rem;
    font-size: 0.9rem;
}
.conv-ai-msg {
    border-left: 3px solid #2d5016;
    padding: 0.5rem 0.75rem;
    margin-bottom: 0.4rem;
    font-size: 0.9rem;
}
.katex { font-size: 1.6em !important; }
.q-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    color: #2d5016;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}
.answer-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    color: #2d5016;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 4px;
}
.dev-reasoning {
    font-size: 0.82rem;
    color: #6b6560;
    font-style: italic;
    padding: 0.5rem 0.75rem;
    border-left: 2px solid #e2ddd6;
    margin-bottom: 0.5rem;
}
</style>
"""
