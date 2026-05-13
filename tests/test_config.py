import os
import unittest
from unittest.mock import patch

from fundakhanya.config import AppSettings, get_settings


class ConfigTests(unittest.TestCase):
    def test_get_settings_reads_environment(self) -> None:
        with patch.dict(
            os.environ,
            {
                "GOOGLE_API_KEY": "test-key",
                "GEMMA_MODEL": "test-model",
                "APP_TITLE": "Custom Title",
                "APP_SUBTITLE": "Custom Subtitle",
                "APP_PAGE_ICON": "K",
                "APP_BUTTON_LABEL": "Create",
                "APP_SPINNER_MESSAGE": "Working...",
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
            ),
        )

    def test_get_settings_requires_api_key(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                get_settings(load_env=False)
