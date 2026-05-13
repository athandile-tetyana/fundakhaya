from __future__ import annotations

import streamlit as st

from fundakhanya.config import DEFAULT_APP_TITLE, DEFAULT_PAGE_ICON, get_settings
from fundakhanya.gemma_client import GemmaClient
from fundakhanya.models import StudyPackRequest
from fundakhanya.study_pack_service import StudyPackService


@st.cache_resource(show_spinner=False)
def get_study_pack_service(api_key: str, model_name: str) -> StudyPackService:
    return StudyPackService(GemmaClient(api_key=api_key, model_name=model_name))


def render_results(results) -> None:
    st.divider()
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Simple Explanation", "Summary", "Quiz Questions", "Flashcards"]
    )

    with tab1:
        st.subheader("Simple Explanation")
        st.write(results.explanation)

    with tab2:
        st.subheader("Summary")
        st.write(results.summary)

    with tab3:
        st.subheader("Quiz Questions")
        st.write(results.quiz_questions)

    with tab4:
        st.subheader("Flashcards")
        st.write(results.flashcards)


def main() -> None:
    st.set_page_config(page_title=DEFAULT_APP_TITLE, page_icon=DEFAULT_PAGE_ICON, layout="wide")

    try:
        settings = get_settings()
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    st.title(settings.app_title)
    st.write(settings.app_subtitle)

    subject = st.text_input("Subject", placeholder="Example: Life Sciences")
    notes = st.text_area(
        "Paste your notes here",
        height=220,
        placeholder="Paste study notes here...",
    )

    if "results" not in st.session_state:
        st.session_state.results = None

    if st.button(settings.button_label, use_container_width=True):
        if not subject.strip():
            st.warning("Please enter the subject.")
        elif not notes.strip():
            st.warning("Please paste some notes first.")
        else:
            with st.spinner(settings.spinner_message):
                try:
                    service = get_study_pack_service(
                        settings.google_api_key,
                        settings.model_name,
                    )
                    request = StudyPackRequest(subject=subject, notes=notes)
                    st.session_state.results = service.generate_study_pack(request)
                except Exception as exc:
                    st.error(f"Error: {exc}")

    if st.session_state.results:
        render_results(st.session_state.results)


if __name__ == "__main__":
    main()
