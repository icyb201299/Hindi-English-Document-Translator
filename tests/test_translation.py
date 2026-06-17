import unittest
from unittest.mock import Mock, patch

from hindi_translator.translation import (
    MODEL_NAMES,
    chunk_text,
    get_model_name,
    translate_text,
)


class TranslationTests(unittest.TestCase):
    def test_chunk_text_preserves_order_and_omits_empty_chunks(self):
        text = "First paragraph.\n\n\nSecond paragraph is longer than the limit."

        result = chunk_text(text, max_chars=20)

        self.assertEqual(
            result,
            ["First paragraph.", "Second paragraph is", "longer than the", "limit."],
        )

    def test_direction_maps_to_expected_model_name(self):
        self.assertEqual(get_model_name("en-hi"), "Helsinki-NLP/opus-mt-en-hi")
        self.assertEqual(get_model_name("hi-en"), "Helsinki-NLP/opus-mt-hi-en")

    def test_translate_text_uses_selected_model_for_each_chunk(self):
        fake_translator = Mock(
            side_effect=[
                [{"translation_text": "नमस्ते"}],
                [{"translation_text": "दुनिया"}],
            ]
        )

        with patch("hindi_translator.translation.get_translator", return_value=fake_translator):
            result = translate_text("Hello\n\nworld", "en-hi")

        self.assertEqual(result, "नमस्ते\n\nदुनिया")
        fake_translator.assert_any_call("Hello", max_length=512)
        fake_translator.assert_any_call("world", max_length=512)

    def test_rejects_unknown_direction(self):
        with self.assertRaisesRegex(ValueError, "Unsupported translation direction"):
            get_model_name("fr-en")

        self.assertEqual(set(MODEL_NAMES), {"en-hi", "hi-en"})


if __name__ == "__main__":
    unittest.main()
