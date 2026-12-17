import string
import unittest

from bot.i18n import (
    SUPPORTED_LANGUAGES,
    TRANSLATIONS,
    category_label,
    normalize_lang,
    service_type_label,
    status_label,
    t,
)


def _placeholders(template: str) -> set[str]:
    formatter = string.Formatter()
    return {
        field_name
        for _, field_name, _, _ in formatter.parse(template)
        if field_name is not None
    }


class TestI18n(unittest.TestCase):
    def test_ru_and_uz_have_identical_keys_and_placeholders(self) -> None:
        self.assertEqual(set(TRANSLATIONS.keys()), set(SUPPORTED_LANGUAGES))
        ru_keys = set(TRANSLATIONS["ru"].keys())
        uz_keys = set(TRANSLATIONS["uz"].keys())
        self.assertEqual(ru_keys, uz_keys)

        for key in ru_keys:
            ru_ph = _placeholders(TRANSLATIONS["ru"][key])
            uz_ph = _placeholders(TRANSLATIONS["uz"][key])
            self.assertEqual(
                ru_ph,
                uz_ph,
                f"Placeholder mismatch for key '{key}': ru={ru_ph}, uz={uz_ph}",
            )

    def test_helpers(self) -> None:
        self.assertEqual(normalize_lang("uz"), "uz")
        self.assertEqual(normalize_lang("ru"), "ru")
        self.assertEqual(normalize_lang("en"), "uz")
        self.assertIn("Zarafshon", t("uz", "main_menu"))
        self.assertIn("Зарафшан", t("ru", "choose_language"))
        self.assertNotEqual(category_label("ru", "pc"), "pc")
        self.assertNotEqual(status_label("uz", "in_progress"), "in_progress")
        self.assertNotEqual(service_type_label("uz", "visit"), "visit")


if __name__ == "__main__":
    unittest.main()
