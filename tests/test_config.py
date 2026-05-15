import os
import unittest
from unittest.mock import patch

from fundakhaya.config import AppSettings, get_settings


class ConfigTests(unittest.TestCase):
    def test_get_settings_reads_environment(self) -> None:
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "test-key",
                "GEMMA_MODEL": "test-model",
                "APP_TITLE": "Custom Title",
                "APP_SUBTITLE": "Custom Subtitle",
                "APP_PAGE_ICON": "K",
                "APP_BUTTON_LABEL": "Create",
                "APP_SPINNER_MESSAGE": "Working...",
                "FUNDAKHAYA_BACKEND_MODE": "a2a",
                "FUNDAKHAYA_A2A_URL": "http://127.0.0.1:8010/a2a/execute",
            },
            clear=True,
        ):
            settings = get_settings(load_env=False)

        self.assertEqual(
            settings,
            AppSettings(
                google_api_key="test-key",
                model_name="test-model",
                app_title="Custom Title",
                app_subtitle="Custom Subtitle",
                page_icon="K",
                button_label="Create",
                spinner_message="Working...",
                backend_mode="a2a",
                a2a_url="http://127.0.0.1:8010/a2a/execute",
            ),
        )

    def test_get_settings_prefers_gemini_api_key(self) -> None:
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "gemini-key",
                "GOOGLE_API_KEY": "google-key",
                "FUNDAKHAYA_BACKEND_MODE": "a2a",
            },
            clear=True,
        ):
            settings = get_settings(load_env=False)

        self.assertEqual(settings.google_api_key, "gemini-key")

    def test_get_settings_falls_back_to_google_api_key(self) -> None:
        with patch.dict(
            os.environ,
            {
                "GOOGLE_API_KEY": "google-key",
                "FUNDAKHAYA_BACKEND_MODE": "a2a",
            },
            clear=True,
        ):
            settings = get_settings(load_env=False)

        self.assertEqual(settings.google_api_key, "google-key")

    def test_get_settings_requires_api_key_in_direct_mode(self) -> None:
        with patch.dict(
            os.environ,
            {"FUNDAKHAYA_BACKEND_MODE": "direct"},
            clear=True,
        ):
            with self.assertRaises(ValueError):
                get_settings(load_env=False)

    def test_get_settings_allows_missing_api_key_in_a2a_mode(self) -> None:
        with patch.dict(
            os.environ,
            {
                "FUNDAKHAYA_BACKEND_MODE": "a2a",
                "FUNDAKHAYA_A2A_URL": "http://localhost:8010/a2a/execute",
            },
            clear=True,
        ):
            settings = get_settings(load_env=False)

        self.assertEqual(settings.google_api_key, "")
        self.assertEqual(settings.backend_mode, "a2a")

    def test_get_settings_rejects_invalid_backend_mode(self) -> None:
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "test-key",
                "FUNDAKHAYA_BACKEND_MODE": "invalid-mode",
            },
            clear=True,
        ):
            with self.assertRaises(ValueError):
                get_settings(load_env=False)

    def test_get_settings_supports_legacy_backend_env_names(self) -> None:
        with patch.dict(
            os.environ,
            {
                "FUNDAKHANYA_BACKEND_MODE": "a2a",
                "FUNDAKHANYA_A2A_URL": "http://127.0.0.1:8010/a2a/execute",
            },
            clear=True,
        ):
            settings = get_settings(load_env=False)

        self.assertEqual(settings.backend_mode, "a2a")
        self.assertEqual(settings.a2a_url, "http://127.0.0.1:8010/a2a/execute")


if __name__ == "__main__":
    unittest.main()

