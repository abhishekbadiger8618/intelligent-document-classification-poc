"""Automated unit tests for Intelligent Document Classification System (Table 2.4)."""

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from pathlib import Path

import joblib

from doc_classifier import (
    build_pipeline,
    clean_text,
    compare_models,
    evaluate,
    load_folder_dataset,
    sample_dataset,
    tokenize,
)


class TestDocClassifier(unittest.TestCase):
    """Eight automated test cases matching Table 2.4 of the internship report."""

    def test_1_clean_text_removes_url_digits_and_punctuation(self) -> None:
        raw = "Check https://example.com/path?x=123 and www.test.org! Order #9876: Ready, Set."
        cleaned = clean_text(raw)
        tokens = cleaned.split()
        self.assertTrue(len(tokens) > 0)
        for tok in tokens:
            self.assertTrue(tok.isalpha(), f"Non-alphabetic token left: {tok}")
            self.assertEqual(tok, tok.lower())
        self.assertNotIn("https", cleaned)
        self.assertNotIn("example", cleaned)
        self.assertNotIn("9876", cleaned)

    def test_2_tokenize_removes_stop_words_and_keeps_content_words(self) -> None:
        sentence = "The machine learning model is used for classification of documents in the system."
        tokens = tokenize(sentence)
        self.assertNotIn("the", tokens)
        self.assertNotIn("is", tokens)
        self.assertNotIn("for", tokens)
        self.assertNotIn("of", tokens)
        self.assertNotIn("in", tokens)
        self.assertIn("machine", tokens)
        self.assertIn("document", tokens)

    def test_3_sample_dataset_10_per_class(self) -> None:
        texts, labels = sample_dataset(n_per_class=10)
        self.assertEqual(len(texts), 40)
        self.assertEqual(len(labels), 40)
        counts = Counter(labels)
        self.assertEqual(len(counts), 4)
        for count in counts.values():
            self.assertEqual(count, 10)

    def test_4_load_folder_dataset_two_categories(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "a").mkdir()
            (root / "b").mkdir()
            (root / "a" / "doc1.txt").write_text("Alpha document sample content.", encoding="utf-8")
            (root / "b" / "doc2.txt").write_text("Beta document sample content.", encoding="utf-8")

            texts, labels = load_folder_dataset(root)
            self.assertEqual(len(texts), 2)
            self.assertEqual(labels, ["a", "b"])

    def test_5_train_predict_save_and_reload_logistic_regression(self) -> None:
        texts, labels = sample_dataset(n_per_class=15)
        pipeline = build_pipeline("lr")
        pipeline.fit(texts, labels)

        with tempfile.TemporaryDirectory() as tmpdir:
            model_path = Path(tmpdir) / "lr_model.joblib"
            joblib.dump(pipeline, model_path)
            reloaded = joblib.load(model_path)

        invoice_sample = "Tax invoice billing statement vendor amount due 450 USD payment terms"
        resume_sample = "Curriculum vitae software engineer Python machine learning skills experience degree"
        legal_sample = "Non disclosure agreement liability indemnification governing law contract clause"

        self.assertEqual(reloaded.predict([invoice_sample])[0], "invoice")
        self.assertEqual(reloaded.predict([resume_sample])[0], "resume")
        self.assertEqual(reloaded.predict([legal_sample])[0], "legal")

    def test_6_evaluate_perfect_predictions(self) -> None:
        y_true = ["invoice", "resume", "legal", "support"]
        y_pred = ["invoice", "resume", "legal", "support"]
        metrics = evaluate(y_true, y_pred)
        self.assertEqual(metrics["accuracy"], 1.0)
        self.assertEqual(metrics["precision"], 1.0)
        self.assertEqual(metrics["recall"], 1.0)
        self.assertEqual(metrics["f1"], 1.0)

    def test_7_evaluate_half_correct_predictions(self) -> None:
        y_true = ["invoice", "invoice", "legal", "legal"]
        y_pred = ["invoice", "legal", "legal", "invoice"]
        metrics = evaluate(y_true, y_pred)
        self.assertEqual(metrics["accuracy"], 0.5)
        for key in ("accuracy", "precision", "recall", "f1"):
            self.assertGreaterEqual(metrics[key], 0.0)
            self.assertLessEqual(metrics[key], 1.0)

    def test_8_compare_models_returns_all_four_models(self) -> None:
        texts, labels = sample_dataset(n_per_class=15)
        results = compare_models(texts, labels)
        self.assertEqual(len(results), 4)
        returned_names = {r["model_name"] for r in results}
        self.assertEqual(
            returned_names,
            {
                "Multinomial Naive Bayes",
                "Logistic Regression",
                "Linear SVM",
                "Random Forest",
            },
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
