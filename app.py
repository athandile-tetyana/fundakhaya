from __future__ import annotations

import streamlit as st

from fundakhaya.a2a_client import A2AClient, A2AClientError, A2AServerUnavailableError
from fundakhaya.backend import UnsupportedBackendModeError, generate_study_pack
from fundakhaya.config import DEFAULT_APP_TITLE, DEFAULT_PAGE_ICON, get_settings
from fundakhaya.gemma_client import GemmaClient
from fundakhaya.models import StudyPackRequest
from fundakhaya.study_pack_service import StudyPackService
from fundakhaya.ui_helpers import DEMO_NOTES, DEMO_SUBJECT, MIN_NOTES_CHARACTERS, validate_student_input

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

    .fk-helper {
        margin-top: 0.2rem;
        color: #475569;
        font-size: 0.92rem;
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
def get_a2a_client(a2a_url: str) -> A2AClient:
    return A2AClient(endpoint_url=a2a_url)


def initialize_state() -> None:
    if "subject_input" not in st.session_state:
        st.session_state.subject_input = ""
    if "notes_input" not in st.session_state:
        st.session_state.notes_input = ""
    if "results" not in st.session_state:
        st.session_state.results = None


def load_demo_notes() -> None:
    st.session_state.subject_input = DEMO_SUBJECT
    st.session_state.notes_input = DEMO_NOTES


def render_hero(app_title: str) -> None:
    st.markdown(
        f"""
        <section class="fk-hero">
            <span class="fk-pill">Student Study Assistant</span>
            <h1>{app_title}</h1>
            <p>
                Turn class notes into a full study pack in seconds: simple explanations, summaries,
                quiz questions, and flashcards that help you revise with confidence.
            </p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_results(results) -> None:
    st.divider()
    st.subheader("Your Study Pack")
    st.caption("Tip: Use the copy icon in each code block to save sections into your own notes app.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Simple Explanation", "Summary", "Quiz Questions", "Flashcards"]
    )

    with tab1:
        st.markdown("Learn the topic in easier language.")
        st.code(results.explanation, language="markdown")

    with tab2:
        st.markdown("Review the key points quickly before tests.")
        st.code(results.summary, language="markdown")

    with tab3:
        st.markdown("Use these questions for active recall practice.")
        st.code(results.quiz_questions, language="markdown")

    with tab4:
        st.markdown("Revise with quick question-answer cards.")
        st.code(results.flashcards, language="markdown")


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
    st.subheader("Build Your Study Pack")
    mode_label = "Direct backend" if settings.backend_mode == "direct" else "A2A backend"
    st.caption(f"Current backend mode: {mode_label}")
    st.markdown(
        "Paste your class notes below. FundaKhaya works best when your notes include key terms, "
        "definitions, and examples."
    )

    left_col, right_col = st.columns([3, 1])
    with left_col:
        subject = st.text_input(
            "Subject",
            key="subject_input",
            placeholder="Example: Life Sciences",
        )
    with right_col:
        st.markdown("<div style='height: 1.85rem;'></div>", unsafe_allow_html=True)
        st.button("Use Sample Notes", on_click=load_demo_notes, use_container_width=True)

    notes = st.text_area(
        "Study Notes",
        key="notes_input",
        height=240,
        placeholder=(
            "Example: Photosynthesis happens in chloroplasts... "
            "Include important terms, steps, and examples from class."
        ),
    )
    st.caption(
        f"Aim for at least {MIN_NOTES_CHARACTERS} characters so your results are more accurate and useful."
    )

    generate_clicked = st.button("Generate My Full Study Pack", use_container_width=True, type="primary")

    if generate_clicked:
        validation_error = validate_student_input(subject, notes)
        if validation_error:
            st.warning(validation_error)
        else:
            with st.spinner("Building your study pack. This may take up to 30 seconds..."):
                try:
                    request = StudyPackRequest(subject=subject, notes=notes)
                    service = None
                    a2a_client = None
                    if settings.backend_mode == "direct":
                        service = get_study_pack_service(
                            settings.google_api_key,
                            settings.model_name,
                        )
                    elif settings.backend_mode == "a2a":
                        a2a_client = get_a2a_client(settings.a2a_url)
                    st.session_state.results = generate_study_pack(
                        request=request,
                        settings=settings,
                        direct_service=service,
                        a2a_client=a2a_client,
                    )
                    st.success("Your study pack is ready.")
                except A2AServerUnavailableError:
                    st.error(
                        "A2A mode is enabled, but the A2A server is not reachable. "
                        f"Start the server first and try again: {settings.a2a_url}"
                    )
                except A2AClientError as exc:
                    st.error(f"Study pack generation failed in A2A mode: {exc}")
                except UnsupportedBackendModeError as exc:
                    st.error(str(exc))
                except Exception:
                    st.error(
                        "We could not generate your study pack right now. "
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

