"""Flask Web Interface & REST API for Intelligent Document Classification System.

Demonstrates the Alpha Innovation Private Limited AI internship prototype:
- Live text & file classification with preprocessing trace
- Multi-model comparison (NB, Logistic Regression, Linear SVM, Random Forest)
- Confusion matrix & misclassified error analysis
- 3-fold GridSearchCV hyperparameter tuning
- Live automated unit test runner (8 test cases)
"""

from __future__ import annotations

import io
import os
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

from doc_classifier import (
    MODEL_REGISTRY,
    RANDOM_SEED,
    build_pipeline,
    compare_models,
    extract_text_from_pdf,
    load_csv_dataset,
    normalize_model_key,
    predict_with_scores,
    sample_dataset,
    tune_logistic_regression,
)
from generate_dataset import build_dataset

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
DEFAULT_DATASET_PATH = DATA_DIR / "documents_dataset.csv"

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB limit

# In-memory cache of trained pipelines keyed by (dataset_mode, model_key, vectorizer, max_ngram)
_PIPELINE_CACHE: dict[tuple[str, str, str, int], Any] = {}
_CUSTOM_DATASET: dict[str, Any] | None = None


def ensure_default_dataset() -> Path:
    if not DEFAULT_DATASET_PATH.exists():
        build_dataset(DEFAULT_DATASET_PATH)
    return DEFAULT_DATASET_PATH


def get_dataset(mode: str = "benchmark") -> tuple[list[str], list[str], str]:
    mode_norm = (mode or "benchmark").strip().lower()
    if mode_norm == "sample":
        texts, labels = sample_dataset(n_per_class=30)
        return texts, labels, "Built-in Synthetic Smoke-Test Dataset (120 docs, 4 classes)"
    if mode_norm == "custom" and _CUSTOM_DATASET is not None:
        return (
            _CUSTOM_DATASET["texts"],
            _CUSTOM_DATASET["labels"],
            f"Uploaded CSV: {_CUSTOM_DATASET['filename']} ({len(_CUSTOM_DATASET['texts'])} docs)",
        )
    path = ensure_default_dataset()
    texts, labels = load_csv_dataset(path)
    return texts, labels, f"Benchmark Dataset: {path.name} ({len(texts)} docs)"


def get_or_train_pipeline(
    dataset_mode: str,
    model_key: str,
    vectorizer: str = "tfidf",
    max_ngram: int = 1,
) -> Any:
    cache_key = (dataset_mode, model_key, vectorizer, max_ngram)
    if cache_key in _PIPELINE_CACHE:
        return _PIPELINE_CACHE[cache_key]

    texts, labels, _ = get_dataset(dataset_mode)
    pipe = build_pipeline(
        model_name=model_key,
        ngram_range=(1, max_ngram),
        vectorizer_type=vectorizer,
        random_state=RANDOM_SEED,
    )
    pipe.fit(texts, labels)
    _PIPELINE_CACHE[cache_key] = pipe
    return pipe


@app.route("/")
def index() -> str:
    return render_template("index.html")


@app.route("/api/info", methods=["GET"])
def api_info() -> Any:
    mode = request.args.get("dataset", "benchmark")
    texts, labels, source_desc = get_dataset(mode)
    counts = dict(sorted(Counter(labels).items()))
    return jsonify(
        {
            "project": "Intelligent Document Classification System",
            "status": "Educational Prototype (First 3 Months Milestone)",
            "student": "Abhishek Siddanna Badiger (23BTCE103)",
            "institution": "Garden City University — Dr. APJ Abdul Kalam School of Engineering",
            "organization": "Alpha Innovation Private Limited, Bengaluru",
            "mentor": "Nosina Moses (Head of Operations)",
            "dataset_mode": mode,
            "dataset_source": source_desc,
            "total_documents": len(texts),
            "category_counts": counts,
            "has_custom_dataset": _CUSTOM_DATASET is not None,
            "custom_filename": _CUSTOM_DATASET["filename"] if _CUSTOM_DATASET else None,
            "models": MODEL_REGISTRY,
        }
    )


@app.route("/api/predict", methods=["POST"])
def api_predict() -> Any:
    text = ""
    model_name = "lr"
    vectorizer = "tfidf"
    max_ngram = 1
    dataset_mode = "benchmark"

    uploaded_filename: str | None = None
    if request.content_type and "multipart/form-data" in request.content_type:
        uploaded = request.files.get("file")
        if uploaded and uploaded.filename:
            uploaded_filename = uploaded.filename
            raw_bytes = uploaded.read()
            if uploaded.filename.lower().endswith(".pdf"):
                try:
                    text = extract_text_from_pdf(raw_bytes)
                except Exception as exc:
                    return jsonify({"error": f"Could not read PDF file: {exc}"}), 400
                if not text.strip():
                    return (
                        jsonify(
                            {
                                "error": "No selectable text found in this PDF (scanned image PDFs require OCR)."
                            }
                        ),
                        400,
                    )
            else:
                text = raw_bytes.decode("utf-8", errors="ignore")
        else:
            text = request.form.get("text", "")
        model_name = request.form.get("model", "lr")
        vectorizer = request.form.get("vectorizer", "tfidf")
        max_ngram = int(request.form.get("max_ngram", 1))
        dataset_mode = request.form.get("dataset_mode", "benchmark")
    else:
        payload = request.get_json(silent=True) or {}
        text = str(payload.get("text", ""))
        model_name = str(payload.get("model", "lr"))
        vectorizer = str(payload.get("vectorizer", "tfidf"))
        max_ngram = int(payload.get("max_ngram", 1))
        dataset_mode = str(payload.get("dataset_mode", "benchmark"))

    if not text.strip():
        return jsonify({"error": "Please provide document text or upload a .txt / .pdf file."}), 400

    model_key = normalize_model_key(model_name)
    pipe = get_or_train_pipeline(dataset_mode, model_key, vectorizer, max_ngram)
    result = predict_with_scores(pipe, text)
    result["extracted_text"] = text
    result["filename"] = uploaded_filename
    result["model_key"] = model_key
    result["model_name"] = MODEL_REGISTRY[model_key]
    result["vectorizer"] = vectorizer
    result["max_ngram"] = max_ngram
    result["dataset_mode"] = dataset_mode
    return jsonify(result)


@app.route("/api/compare", methods=["POST"])
def api_compare() -> Any:
    payload = request.get_json(silent=True) or {}
    dataset_mode = str(payload.get("dataset_mode", "benchmark"))
    vectorizer = str(payload.get("vectorizer", "tfidf"))
    max_ngram = int(payload.get("max_ngram", 1))

    texts, labels, source_desc = get_dataset(dataset_mode)
    results = compare_models(
        texts,
        labels,
        ngram_range=(1, max_ngram),
        vectorizer_type=vectorizer,
        random_state=RANDOM_SEED,
    )
    best_model = max(results, key=lambda r: (r["f1"], r["accuracy"]))
    return jsonify(
        {
            "dataset_mode": dataset_mode,
            "dataset_source": source_desc,
            "total_documents": len(texts),
            "vectorizer": vectorizer,
            "ngram_range": [1, max_ngram],
            "best_model": best_model["model_name"],
            "results": results,
        }
    )


@app.route("/api/tune", methods=["POST"])
def api_tune() -> Any:
    payload = request.get_json(silent=True) or {}
    dataset_mode = str(payload.get("dataset_mode", "benchmark"))
    texts, labels, source_desc = get_dataset(dataset_mode)

    tune_out = tune_logistic_regression(texts, labels, random_state=RANDOM_SEED, cv_folds=3)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    tuned_path = MODELS_DIR / "tuned_logistic_regression.joblib"
    joblib.dump(tune_out["best_estimator"], tuned_path)

    return jsonify(
        {
            "dataset_source": source_desc,
            "best_params": tune_out["best_params"],
            "best_cv_f1": tune_out["best_cv_f1"],
            "cv_folds": tune_out["cv_folds"],
            "elapsed_ms": tune_out["elapsed_ms"],
            "test_metrics": tune_out["test_metrics"],
            "cv_results": tune_out["cv_results"],
            "saved_path": str(tuned_path.relative_to(BASE_DIR)),
        }
    )


@app.route("/api/save-model", methods=["POST"])
def api_save_model() -> Any:
    payload = request.get_json(silent=True) or {}
    dataset_mode = str(payload.get("dataset_mode", "benchmark"))
    model_key = normalize_model_key(str(payload.get("model", "lr")))
    vectorizer = str(payload.get("vectorizer", "tfidf"))
    max_ngram = int(payload.get("max_ngram", 1))

    pipe = get_or_train_pipeline(dataset_mode, model_key, vectorizer, max_ngram)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = MODELS_DIR / "doc_classifier.joblib"
    joblib.dump(pipe, out_path)
    return jsonify(
        {
            "message": f"Saved {MODEL_REGISTRY[model_key]} pipeline to models/doc_classifier.joblib",
            "path": str(out_path.relative_to(BASE_DIR)),
        }
    )


@app.route("/api/upload-csv", methods=["POST"])
def api_upload_csv() -> Any:
    global _CUSTOM_DATASET
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename:
        return jsonify({"error": "No CSV file uploaded."}), 400

    text_col = request.form.get("text_col", "text").strip() or "text"
    label_col = request.form.get("label_col", "label").strip() or "label"

    try:
        df = pd.read_csv(uploaded.stream)
    except Exception as exc:
        return jsonify({"error": f"Failed to parse CSV: {exc}"}), 400

    if text_col not in df.columns or label_col not in df.columns:
        return (
            jsonify(
                {
                    "error": f"Columns '{text_col}' and '{label_col}' not found. Available: {list(df.columns)}"
                }
            ),
            400,
        )

    df = df[[text_col, label_col]].dropna()
    texts = [str(t).strip() for t in df[text_col].tolist() if str(t).strip()]
    labels = [
        str(lbl).strip()
        for t, lbl in zip(df[text_col].tolist(), df[label_col].tolist())
        if str(t).strip()
    ]
    if len(texts) < 12 or len(set(labels)) < 2:
        return (
            jsonify(
                {
                    "error": "CSV must contain at least 12 non-empty rows across at least 2 categories."
                }
            ),
            400,
        )

    _CUSTOM_DATASET = {
        "filename": uploaded.filename,
        "texts": texts,
        "labels": labels,
    }
    # Clear cached custom pipelines
    for key in [k for k in _PIPELINE_CACHE if k[0] == "custom"]:
        _PIPELINE_CACHE.pop(key, None)

    return jsonify(
        {
            "filename": uploaded.filename,
            "total_documents": len(texts),
            "category_counts": dict(sorted(Counter(labels).items())),
        }
    )


@app.route("/api/tests", methods=["POST"])
def api_tests() -> Any:
    """Execute the 8 automated unit tests and return structured results."""
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=str(BASE_DIR), pattern="test_*.py")

    test_cases: list[dict[str, Any]] = []

    class StructuredResult(unittest.TextTestResult):
        def addSuccess(self, test: unittest.TestCase) -> None:
            super().addSuccess(test)
            test_cases.append({"name": test.id().split(".")[-1], "status": "passed", "detail": ""})

        def addFailure(self, test: unittest.TestCase, err: Any) -> None:
            super().addFailure(test, err)
            test_cases.append(
                {
                    "name": test.id().split(".")[-1],
                    "status": "failed",
                    "detail": self._exc_info_to_string(err, test),
                }
            )

        def addError(self, test: unittest.TestCase, err: Any) -> None:
            super().addError(test, err)
            test_cases.append(
                {
                    "name": test.id().split(".")[-1],
                    "status": "error",
                    "detail": self._exc_info_to_string(err, test),
                }
            )

    buf = io.StringIO()
    runner = unittest.TextTestRunner(stream=buf, verbosity=2, resultclass=StructuredResult)
    result = runner.run(suite)

    # Also run CLI smoke test `python doc_classifier.py compare --sample`
    smoke_proc = subprocess.run(
        [sys.executable, str(BASE_DIR / "doc_classifier.py"), "compare", "--sample"],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
        timeout=30,
    )

    return jsonify(
        {
            "total": result.testsRun,
            "passed": result.testsRun - len(result.failures) - len(result.errors),
            "failures": len(result.failures),
            "errors": len(result.errors),
            "all_passed": result.wasSuccessful(),
            "cases": test_cases,
            "raw_output": buf.getvalue(),
            "smoke_test_rc": smoke_proc.returncode,
            "smoke_test_output": smoke_proc.stdout + smoke_proc.stderr,
        }
    )


if __name__ == "__main__":
    ensure_default_dataset()
    port = int(os.environ.get("PORT", "5000"))
    print(f"Starting Intelligent Document Classification Dev Server at http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=True)
