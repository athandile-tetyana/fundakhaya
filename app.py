from __future__ import annotations

import logging

import streamlit as st

from fundakhaya.a2a_client import A2AClient, A2AClientError, A2AServerUnavailableError
from fundakhaya.backend import UnsupportedBackendModeError, generate_learning_response
from fundakhaya.config import DEFAULT_APP_TITLE, DEFAULT_PAGE_ICON, get_settings
from fundakhaya.gemma_client import GemmaClient
from fundakhaya.learning_service import LearningService, LearningValidationError
from fundakhaya.models import LearningRequest
from fundakhaya.study_pack_service import StudyPackService
from fundakhaya.ui_helpers import (
    DEMO_DIFFICULTY,
    DEMO_SUBJECT,
    MIN_INPUT_CHARACTERS,
    MODE_HELP_TEXT,
    MODE_INPUT_LABEL,
    MODE_INPUT_PLACEHOLDER,
    get_demo_input,
    get_difficulty_options,
    get_mode_label,
    get_mode_options,
    get_subject_options,
    validate_learning_input,
)

LOGGER = logging.getLogger(__name__)

APP_STYLES = """
<style>
    :root {
        --fk-bg-soft: #f3f7fb;
        --fk-surface: #ffffff;
        --fk-primary: #1864ab;
        --fk-primary-soft: #dbeafe;
        --fk-heading: #0f172a;
        --fk-body: #334155;
        --fk-border: #dbe4ef;
    }

    .stApp {
        background: radial-gradient(circle at top right, #e6f0ff 0%, #f7fbff 40%, #ffffff 100%);
        color: var(--fk-body);
    }

    .fk-hero {
        background: linear-gradient(135deg, #0f3d79 0%, #1864ab 60%, #1f7bc2 100%);
        border-radius: 1rem;
        padding: 1.4rem;
        margin-bottom: 1rem;
        color: #ffffff;
        box-shadow: 0 10px 28px rgba(15, 61, 121, 0.24);
    }

    .fk-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.4);
        border-radius: 999px;
        padding: 0.22rem 0.7rem;
        font-size: 0.8rem;
        margin-bottom: 0.55rem;
    }

    .fk-hero h1 {
        margin: 0;
        font-size: 2rem;
        line-height: 1.2;
        color: #ffffff;
    }

    .fk-hero p {
        margin-top: 0.65rem;
        margin-bottom: 0;
        line-height: 1.5;
        font-size: 1rem;
        color: #e8f1ff;
    }

    .fk-section-card {
        background: var(--fk-surface);
        border: 1px solid var(--fk-border);
        border-radius: 1rem;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 18px rgba(15, 23, 42, 0.05);
    }

    .fk-footer {
        margin-top: 1.8rem;
        margin-bottom: 0.3rem;
        text-align: center;
        color: #64748b;
        font-size: 0.9rem;
    }

    @media (max-width: 900px) {
        .fk-hero {
            padding: 1.05rem;
        }

        .fk-hero h1 {
            font-size: 1.6rem;
        }

        .fk-section-card {
            padding: 0.85rem;
        }
    }
</style>
"""


@st.cache_resource(show_spinner=False)
def get_study_pack_service(api_key: str, model_name: str) -> StudyPackService:
    return StudyPackService(GemmaClient(api_key=api_key, model_name=model_name))


@st.cache_resource(show_spinner=False)
def get_learning_service(api_key: str, model_name: str) -> LearningService:
    client = GemmaClient(api_key=api_key, model_name=model_name)
    study_pack_service = StudyPackService(client)
    return LearningService(client, study_pack_service=study_pack_service)


@st.cache_resource(show_spinner=False)
def get_a2a_client(a2a_url: str) -> A2AClient:
    return A2AClient(endpoint_url=a2a_url)


def initialize_state() -> None:
    if "mode_input" not in st.session_state:
        st.session_state.mode_input = "study_pack"
    if "subject_input" not in st.session_state:
        st.session_state.subject_input = DEMO_SUBJECT
    if "difficulty_input" not in st.session_state:
        st.session_state.difficulty_input = DEMO_DIFFICULTY
    if "input_text_input" not in st.session_state:
        st.session_state.input_text_input = ""
    if "results" not in st.session_state:
        st.session_state.results = None


def load_demo_input() -> None:
    selected_mode = st.session_state.mode_input
    st.session_state.subject_input = DEMO_SUBJECT
    st.session_state.difficulty_input = DEMO_DIFFICULTY
    st.session_state.input_text_input = get_demo_input(selected_mode)


def render_hero(app_title: str) -> None:
    st.markdown(
        f"""
        <section class="fk-hero">
            <span class="fk-pill">Student Learning Assistant</span>
            <h1>{app_title}</h1>
            <p>
                Switch between study packs, hard-question help, step-by-step practice solving,
                and exam revision support across multiple school subjects.
            </p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_results(results) -> None:
    st.divider()
    st.subheader(results.headline)
    st.caption(
        f"Mode: {get_mode_label(results.mode)} | Subject: {results.subject} | Difficulty: {results.difficulty}"
    )
    st.caption("Tip: Use the copy icon in each code block to save sections into your own notes app.")

    tab_titles = [section.title for section in results.sections]
    tabs = st.tabs(tab_titles)

    for tab, section in zip(tabs, results.sections):
        with tab:
            st.code(section.content, language="markdown")


def main() -> None:
    st.set_page_config(page_title=DEFAULT_APP_TITLE, page_icon=DEFAULT_PAGE_ICON, layout="wide")

    try:
        settings = get_settings()
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    st.markdown(APP_STYLES, unsafe_allow_html=True)
    initialize_state()
    render_hero(settings.app_title)

    st.markdown('<section class="fk-section-card">', unsafe_allow_html=True)
    st.subheader("Build Your Learning Session")
    mode_label = "Direct backend" if settings.backend_mode == "direct" else "A2A backend"
    st.caption(f"Current backend mode: {mode_label}")

    mode_col, subject_col, difficulty_col = st.columns(3)
    with mode_col:
        mode = st.selectbox(
            "Learning Mode",
            options=get_mode_options(),
            format_func=get_mode_label,
            key="mode_input",
        )
    with subject_col:
        subject = st.selectbox(
            "Subject",
            options=get_subject_options(),
            key="subject_input",
        )
    with difficulty_col:
        difficulty = st.selectbox(
            "Difficulty",
            options=get_difficulty_options(),
            key="difficulty_input",
        )

    st.markdown(MODE_HELP_TEXT[mode])

    content_col, action_col = st.columns([4, 1])
    with content_col:
        input_text = st.text_area(
            MODE_INPUT_LABEL[mode],
            key="input_text_input",
            height=260,
            placeholder=MODE_INPUT_PLACEHOLDER[mode],
        )
    with action_col:
        st.markdown("<div style='height: 1.9rem;'></div>", unsafe_allow_html=True)
        st.button("Use Sample Input", on_click=load_demo_input, use_container_width=True)

    st.caption(
        f"Aim for at least {MIN_INPUT_CHARACTERS} characters so your learning output is more accurate and useful."
    )

    generate_clicked = st.button("Generate Learning Support", use_container_width=True, type="primary")

    if generate_clicked:
        validation_error = validate_learning_input(mode, subject, difficulty, input_text)
        if validation_error:
            st.warning(validation_error)
        else:
            with st.spinner("Building your learning support. This may take up to 30 seconds..."):
                try:
                    request = LearningRequest(
                        mode=mode,
                        subject=subject,
                        difficulty=difficulty,
                        input_text=input_text,
                    )

                    direct_learning_service = None
                    a2a_client = None
                    if settings.backend_mode == "direct":
                        direct_learning_service = get_learning_service(
                            settings.google_api_key,
                            settings.model_name,
                        )
                    elif settings.backend_mode == "a2a":
                        a2a_client = get_a2a_client(settings.a2a_url)

                    st.session_state.results = generate_learning_response(
                        request=request,
                        settings=settings,
                        direct_learning_service=direct_learning_service,
                        a2a_client=a2a_client,
                    )
                    st.success("Your learning support is ready.")
                except LearningValidationError as exc:
                    st.warning(str(exc))
                except A2AServerUnavailableError:
                    st.error(
                        "A2A mode is enabled, but the A2A server is not reachable. "
                        f"Start the server first and try again: {settings.a2a_url}"
                    )
                except A2AClientError as exc:
                    st.error(f"Learning generation failed in A2A mode: {exc}")
                except UnsupportedBackendModeError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    LOGGER.exception(
                        "Learning support generation failed. backend_mode=%s mode=%s subject=%s difficulty=%s error=%s",
                        settings.backend_mode,
                        mode,
                        subject,
                        difficulty,
                        type(exc).__name__,
                    )
                    st.error(
                        "We could not generate learning support right now. "
                        "Please try again in a moment."
                    )

    st.markdown("</section>", unsafe_allow_html=True)

    if st.session_state.results:
        render_results(st.session_state.results)

    st.markdown(
        '<div class="fk-footer">Built for student learning. Always verify important facts with your teacher or textbook.</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
