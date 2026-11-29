"""Intelligent Document Classification System (Educational Prototype).

Implements text preprocessing, TF-IDF / Bag-of-Words feature extraction,
model training, evaluation, comparison, hyperparameter tuning, and a CLI
for the Alpha Innovation Private Limited AI internship project.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import random
import re
import time
from pathlib import Path
from typing import Any, BinaryIO, Sequence

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

RANDOM_SEED = 42

# Built-in English stop words so tokenization works reliably even without
# downloading external NLTK corpora; augmented with NLTK stop words if present.
_FALLBACK_STOP_WORDS: frozenset[str] = frozenset(
    {
        "a", "about", "above", "after", "again", "against", "all", "am", "an",
        "and", "any", "are", "aren", "as", "at", "be", "because", "been",
        "before", "being", "below", "between", "both", "but", "by", "can",
        "couldn", "did", "didn", "do", "does", "doesn", "doing", "don",
        "down", "during", "each", "few", "for", "from", "further", "had",
        "hadn", "has", "hasn", "have", "haven", "having", "he", "her", "here",
        "hers", "herself", "him", "himself", "his", "how", "i", "if", "in",
        "into", "is", "isn", "it", "its", "itself", "just", "ll", "m", "ma",
        "me", "mightn", "more", "most", "mustn", "my", "myself", "needn", "no",
        "nor", "not", "now", "o", "of", "off", "on", "once", "only", "or",
        "other", "our", "ours", "ourselves", "out", "over", "own", "re", "s",
        "same", "shan", "she", "should", "shouldn", "so", "some", "such", "t",
        "than", "that", "the", "their", "theirs", "them", "themselves", "then",
        "there", "these", "they", "this", "those", "through", "to", "too",
        "under", "until", "up", "ve", "very", "was", "wasn", "we", "were",
        "weren", "what", "when", "where", "which", "while", "who", "whom",
        "why", "will", "with", "won", "wouldn", "y", "you", "your", "yours",
        "yourself", "yourselves",
    }
)


def _get_stop_words() -> frozenset[str]:
    """Return English stop words using NLTK if downloaded, else built-in set."""
    try:
        from nltk.corpus import stopwords  # type: ignore

        return frozenset(stopwords.words("english")) | _FALLBACK_STOP_WORDS
    except Exception:
        return _FALLBACK_STOP_WORDS


STOP_WORDS: frozenset[str] = _get_stop_words()

MODEL_REGISTRY: dict[str, str] = {
    "nb": "Multinomial Naive Bayes",
    "lr": "Logistic Regression",
    "svm": "Linear SVM",
    "rf": "Random Forest",
}

_MODEL_ALIASES: dict[str, str] = {
    "nb": "nb",
    "multinomial_nb": "nb",
    "multinomial naive bayes": "nb",
    "naive_bayes": "nb",
    "lr": "lr",
    "logistic_regression": "lr",
    "logistic regression": "lr",
    "svm": "svm",
    "linear_svm": "svm",
    "linear svm": "svm",
    "svc": "svm",
    "rf": "rf",
    "random_forest": "rf",
    "random forest": "rf",
}

_URL_RE = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)
_NON_ALPHA_RE = re.compile(r"[^a-z\s]+")
_WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """Lower-case text and remove URLs, digits, punctuation, and extra whitespace."""
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    cleaned = text.lower()
    cleaned = _URL_RE.sub(" ", cleaned)
    cleaned = _NON_ALPHA_RE.sub(" ", cleaned)
    cleaned = _WHITESPACE_RE.sub(" ", cleaned).strip()
    return cleaned


def simple_stem(word: str) -> str:
    """Apply light rule-based suffix normalization to an alphabetic token."""
    if len(word) <= 3:
        return word
    for suffix, replacement in (
        ("ational", "ate"),
        ("tional", "tion"),
        ("ization", "ize"),
        ("ation", "ate"),
        ("iness", "y"),
        ("fulness", "ful"),
        ("ousness", "ous"),
        ("iveness", "ive"),
        ("ement", ""),
        ("ment", ""),
        ("ness", ""),
        ("ingly", ""),
        ("edly", ""),
        ("ies", "y"),
        ("ied", "y"),
        ("ing", ""),
        ("ers", "er"),
        ("ed", ""),
        ("ly", ""),
        ("es", ""),
        ("s", ""),
    ):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            stem = word[: -len(suffix)] + replacement
            # Collapse doubled trailing consonant after -ing / -ed removal (e.g. running -> run)
            if suffix in ("ing", "ed") and len(stem) >= 3 and stem[-1] == stem[-2]:
                stem = stem[:-1]
            return stem
    return word


def tokenize(text: str, apply_stemming: bool = True) -> list[str]:
    """Clean text, split into tokens, remove stop words/short tokens, and normalize."""
    cleaned = clean_text(text)
    if not cleaned:
        return []
    tokens: list[str] = []
    for raw_token in cleaned.split():
        if raw_token in STOP_WORDS or len(raw_token) <= 2:
            continue
        normalized = simple_stem(raw_token) if apply_stemming else raw_token
        if len(normalized) > 1 and normalized not in STOP_WORDS:
            tokens.append(normalized)
    return tokens


def _pipeline_tokenizer(text: str) -> list[str]:
    """Module-level tokenizer entrypoint safe for joblib serialization."""
    return tokenize(text, apply_stemming=True)


def load_folder_dataset(folder_path: str | Path) -> tuple[list[str], list[str]]:
    """Load labelled documents from category subdirectories inside folder_path."""
    root = Path(folder_path)
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Dataset folder not found: {root}")

    texts: list[str] = []
    labels: list[str] = []
    for category_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        label = category_dir.name
        for file_path in sorted(p for p in category_dir.iterdir() if p.is_file()):
            content = file_path.read_text(encoding="utf-8", errors="ignore").strip()
            if content:
                texts.append(content)
                labels.append(label)

    if not texts:
        raise ValueError(f"No readable documents found in {root}")
    return texts, labels


def load_csv_dataset(
    csv_path: str | Path,
    text_col: str = "text",
    label_col: str = "label",
) -> tuple[list[str], list[str]]:
    """Load labelled documents from a CSV file with text and label columns."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV dataset not found: {path}")

    df = pd.read_csv(path)
    if text_col not in df.columns or label_col not in df.columns:
        raise ValueError(
            f"CSV must contain '{text_col}' and '{label_col}' columns; found {list(df.columns)}"
        )

    df = df[[text_col, label_col]].dropna()
    texts = [str(t).strip() for t in df[text_col].tolist() if str(t).strip()]
    labels = [
        str(lbl).strip()
        for t, lbl in zip(df[text_col].tolist(), df[label_col].tolist())
        if str(t).strip()
    ]
    if not texts:
        raise ValueError(f"CSV dataset {path} contains no non-empty rows.")
    return texts, labels


def sample_dataset(n_per_class: int = 30, seed: int = RANDOM_SEED) -> tuple[list[str], list[str]]:
    """Generate a synthetic multi-category dataset strictly for smoke testing."""
    if n_per_class < 1:
        raise ValueError("n_per_class must be at least 1")

    rng = random.Random(seed)
    templates: dict[str, list[str]] = {
        "invoice": [
            "Invoice number {id} issued for consulting services total amount due {amt} USD payment terms net thirty days.",
            "Tax invoice billing statement vendor charges subtotal {amt} GST included remittance bank account details.",
            "Accounts payable invoice reference {id} purchase order settlement due date next Friday balance {amt}.",
            "Monthly software subscription invoice itemized line items unit price quantity total payable {amt}.",
        ],
        "resume": [
            "Curriculum vitae software engineer Python machine learning scikit learn NLP experience bachelor technology degree.",
            "Candidate resume summary data analyst skilled in pandas numpy SQL data visualization internship projects.",
            "Professional profile AI developer education computer science skills deep learning model evaluation GitHub portfolio.",
            "Job applicant resume work history backend engineering API development automated testing academic achievements.",
        ],
        "legal": [
            "Non disclosure agreement confidential information obligations governing law jurisdiction arbitration clause.",
            "Master service agreement indemnification liability limitation termination notice intellectual property rights.",
            "Legal contract between parties warranties covenants compliance regulatory statute effective date signature.",
            "Lease agreement terms conditions breach remedies dispute resolution binding contract provisions.",
        ],
        "support": [
            "Customer support ticket user cannot reset account password login error code received on dashboard.",
            "Helpdesk issue report application crashes during file upload please investigate urgent bug fix needed.",
            "Technical assistance request billing portal timeout slow response trouble ticket priority high.",
            "Support inquiry installation failed missing dependency troubleshooting steps requested by client.",
        ],
    }

    texts: list[str] = []
    labels: list[str] = []
    for label, pool in templates.items():
        for idx in range(n_per_class):
            tpl = pool[idx % len(pool)]
            doc = tpl.format(id=1000 + idx, amt=rng.randint(120, 9800))
            texts.append(doc)
            labels.append(label)

    return texts, labels


def normalize_model_key(model_name: str) -> str:
    """Resolve friendly model names or aliases to canonical keys (nb/lr/svm/rf)."""
    key = _MODEL_ALIASES.get(model_name.strip().lower())
    if not key:
        raise ValueError(
            f"Unsupported model '{model_name}'. Choose from: {', '.join(MODEL_REGISTRY)}"
        )
    return key


def _make_estimator(model_key: str, random_state: int = RANDOM_SEED) -> Any:
    if model_key == "nb":
        return MultinomialNB()
    if model_key == "lr":
        return LogisticRegression(max_iter=1000, random_state=random_state)
    if model_key == "svm":
        return LinearSVC(random_state=random_state)
    if model_key == "rf":
        return RandomForestClassifier(n_estimators=150, random_state=random_state)
    raise ValueError(f"Unknown model key: {model_key}")


def build_pipeline(
    model_name: str = "lr",
    ngram_range: tuple[int, int] = (1, 1),
    vectorizer_type: str = "tfidf",
    random_state: int = RANDOM_SEED,
) -> Pipeline:
    """Combine feature extraction (TF-IDF or Bag-of-Words) and a classifier in one Pipeline."""
    model_key = normalize_model_key(model_name)

    # Ensure joblib pickles reference doc_classifier._pipeline_tokenizer even when run as __main__
    if _pipeline_tokenizer.__module__ == "__main__":
        import doc_classifier as _dc  # type: ignore

        tok_fn = _dc._pipeline_tokenizer
    else:
        tok_fn = _pipeline_tokenizer

    vec_mode = vectorizer_type.strip().lower()
    if vec_mode == "tfidf":
        vectorizer = TfidfVectorizer(
            tokenizer=tok_fn,
            token_pattern=None,
            lowercase=False,
            ngram_range=ngram_range,
        )
    elif vec_mode in ("bow", "count"):
        vectorizer = CountVectorizer(
            tokenizer=tok_fn,
            token_pattern=None,
            lowercase=False,
            ngram_range=ngram_range,
        )
    else:
        raise ValueError(f"Unsupported vectorizer_type '{vectorizer_type}'. Use 'tfidf' or 'bow'.")

    estimator = _make_estimator(model_key, random_state=random_state)
    return Pipeline([("vectorizer", vectorizer), ("classifier", estimator)])


def evaluate(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    labels: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Compute Accuracy and weighted/macro Precision, Recall, F1-Score, and confusion matrix."""
    label_list = list(labels) if labels is not None else sorted(set(y_true) | set(y_pred))
    acc = float(accuracy_score(y_true, y_pred))
    prec = float(precision_score(y_true, y_pred, average="weighted", zero_division=0))
    rec = float(recall_score(y_true, y_pred, average="weighted", zero_division=0))
    f1 = float(f1_score(y_true, y_pred, average="weighted", zero_division=0))
    macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
    cm = confusion_matrix(y_true, y_pred, labels=label_list).tolist()
    report_dict = classification_report(
        y_true, y_pred, labels=label_list, output_dict=True, zero_division=0
    )

    return {
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "macro_f1": round(macro_f1, 4),
        "labels": label_list,
        "confusion_matrix": cm,
        "per_class": {
            lbl: {
                "precision": round(float(report_dict[lbl]["precision"]), 4),
                "recall": round(float(report_dict[lbl]["recall"]), 4),
                "f1": round(float(report_dict[lbl]["f1-score"]), 4),
                "support": int(report_dict[lbl]["support"]),
            }
            for lbl in label_list
            if lbl in report_dict
        },
    }


def compare_models(
    texts: Sequence[str],
    labels: Sequence[str],
    test_size: float = 0.25,
    random_state: int = RANDOM_SEED,
    ngram_range: tuple[int, int] = (1, 1),
    vectorizer_type: str = "tfidf",
) -> list[dict[str, Any]]:
    """Train and evaluate NB, Logistic Regression, Linear SVM, and Random Forest on one split."""
    x_train, x_test, y_train, y_test = train_test_split(
        list(texts),
        list(labels),
        test_size=test_size,
        random_state=random_state,
        stratify=list(labels),
    )
    class_labels = sorted(set(labels))
    results: list[dict[str, Any]] = []

    for key, display_name in MODEL_REGISTRY.items():
        t0 = time.perf_counter()
        pipe = build_pipeline(
            model_name=key,
            ngram_range=ngram_range,
            vectorizer_type=vectorizer_type,
            random_state=random_state,
        )
        pipe.fit(x_train, y_train)
        y_pred = pipe.predict(x_test)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        metrics = evaluate(y_test, y_pred, labels=class_labels)
        misclassified = [
            {
                "text": text,
                "actual": actual,
                "predicted": pred,
            }
            for text, actual, pred in zip(x_test, y_test, y_pred)
            if actual != pred
        ]

        results.append(
            {
                "model_key": key,
                "model_name": display_name,
                "vectorizer": vectorizer_type,
                "ngram_range": list(ngram_range),
                "train_size": len(x_train),
                "test_size": len(x_test),
                "elapsed_ms": elapsed_ms,
                "misclassified_count": len(misclassified),
                "misclassified_examples": misclassified[:15],
                **metrics,
            }
        )

    return results


def tune_logistic_regression(
    texts: Sequence[str],
    labels: Sequence[str],
    test_size: float = 0.25,
    random_state: int = RANDOM_SEED,
    cv_folds: int = 3,
) -> dict[str, Any]:
    """Run GridSearchCV with 3-fold CV over regularization strength C and n-gram range."""
    x_train, x_test, y_train, y_test = train_test_split(
        list(texts),
        list(labels),
        test_size=test_size,
        random_state=random_state,
        stratify=list(labels),
    )

    pipeline = build_pipeline("lr", random_state=random_state)
    param_grid = {
        "vectorizer__ngram_range": [(1, 1), (1, 2)],
        "classifier__C": [0.1, 1.0, 5.0, 10.0],
    }

    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)
    grid = GridSearchCV(
        estimator=pipeline,
        param_grid=param_grid,
        cv=cv,
        scoring="f1_weighted",
        n_jobs=1,
        refit=True,
    )
    t0 = time.perf_counter()
    grid.fit(x_train, y_train)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    y_pred = grid.predict(x_test)
    test_metrics = evaluate(y_test, y_pred, labels=sorted(set(labels)))

    cv_rows = []
    for params, mean_score, std_score, rank in zip(
        grid.cv_results_["params"],
        grid.cv_results_["mean_test_score"],
        grid.cv_results_["std_test_score"],
        grid.cv_results_["rank_test_score"],
    ):
        cv_rows.append(
            {
                "rank": int(rank),
                "C": params["classifier__C"],
                "ngram_range": list(params["vectorizer__ngram_range"]),
                "mean_cv_f1": round(float(mean_score), 4),
                "std_cv_f1": round(float(std_score), 4),
            }
        )
    cv_rows.sort(key=lambda r: r["rank"])

    return {
        "best_params": {
            "C": grid.best_params_["classifier__C"],
            "ngram_range": list(grid.best_params_["vectorizer__ngram_range"]),
        },
        "best_cv_f1": round(float(grid.best_score_), 4),
        "cv_folds": cv_folds,
        "elapsed_ms": elapsed_ms,
        "test_metrics": test_metrics,
        "cv_results": cv_rows,
        "best_estimator": grid.best_estimator_,
    }


def predict_with_scores(pipeline: Pipeline, text: str) -> dict[str, Any]:
    """Predict category, preprocessing trace, and per-class confidence scores for a text."""
    cleaned = clean_text(text)
    tokens = tokenize(text, apply_stemming=True)
    prediction = str(pipeline.predict([text])[0])

    classes = [str(c) for c in pipeline.classes_]
    classifier = pipeline.named_steps["classifier"]
    scores: dict[str, float] = {}

    if hasattr(classifier, "predict_proba"):
        probs = pipeline.predict_proba([text])[0]
        scores = {cls: round(float(p), 4) for cls, p in zip(classes, probs)}
    elif hasattr(classifier, "decision_function"):
        margins = pipeline.decision_function([text])[0]
        arr = np.atleast_1d(np.asarray(margins, dtype=float))
        if arr.shape[0] == 1 and len(classes) == 2:
            arr = np.array([-arr[0], arr[0]], dtype=float)
        # Softmax over decision margins for intuitive relative confidence display
        exp_vals = np.exp(arr - np.max(arr))
        probs = exp_vals / np.sum(exp_vals)
        scores = {cls: round(float(p), 4) for cls, p in zip(classes, probs)}
    else:
        scores = {cls: (1.0 if cls == prediction else 0.0) for cls in classes}

    # Extract top TF-IDF / weighted terms present in this document
    vectorizer = pipeline.named_steps["vectorizer"]
    vec = vectorizer.transform([text])
    feature_names = vectorizer.get_feature_names_out()
    row = vec.toarray()[0]
    nonzero_idx = np.where(row > 0)[0]
    top_indices = sorted(nonzero_idx, key=lambda idx: row[idx], reverse=True)[:12]
    top_terms = [
        {"term": str(feature_names[idx]), "weight": round(float(row[idx]), 4)}
        for idx in top_indices
    ]

    return {
        "prediction": prediction,
        "confidence": scores.get(prediction, 1.0),
        "scores": dict(sorted(scores.items(), key=lambda kv: kv[1], reverse=True)),
        "cleaned_text": cleaned,
        "tokens": tokens,
        "top_terms": top_terms,
    }


def extract_text_from_pdf(source: str | Path | bytes | BinaryIO) -> str:
    """Extract selectable text from a PDF file path, bytes, or binary stream."""
    from pypdf import PdfReader

    if isinstance(source, (str, Path)):
        reader = PdfReader(str(source))
    elif isinstance(source, (bytes, bytearray)):
        reader = PdfReader(io.BytesIO(bytes(source)))
    else:
        reader = PdfReader(source)

    pages = [(page.extract_text() or "").strip() for page in reader.pages]
    return "\n".join(p for p in pages if p).strip()


def _load_cli_dataset(args: argparse.Namespace) -> tuple[list[str], list[str]]:
    if getattr(args, "sample", False):
        return sample_dataset()
    if getattr(args, "folder", None):
        return load_folder_dataset(args.folder)
    if getattr(args, "csv", None):
        return load_csv_dataset(args.csv, text_col=args.text_col, label_col=args.label_col)
    default_csv = Path(__file__).parent / "data" / "documents_dataset.csv"
    if default_csv.exists():
        return load_csv_dataset(default_csv)
    return sample_dataset()


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Intelligent Document Classification System CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("compare", "train"):
        p = sub.add_parser(name)
        src = p.add_mutually_exclusive_group()
        src.add_argument("--sample", action="store_true", help="Use built-in synthetic dataset")
        src.add_argument("--folder", type=str, help="Path to category-subfolder dataset")
        src.add_argument("--csv", type=str, help="Path to CSV dataset")
        p.add_argument("--text-col", default="text", help="Text column name for CSV")
        p.add_argument("--label-col", default="label", help="Label column name for CSV")
        p.add_argument(
            "--vectorizer",
            choices=["tfidf", "bow"],
            default="tfidf",
            help="Feature extractor (tfidf or bow)",
        )
        p.add_argument("--max-ngram", type=int, default=1, choices=[1, 2], help="Max n-gram")
        if name == "train":
            p.add_argument(
                "--model",
                default="lr",
                help="Model to train: nb, lr, svm, or rf",
            )
            p.add_argument(
                "--output",
                default="models/doc_classifier.joblib",
                help="Path to save the trained pipeline",
            )

    pred = sub.add_parser("predict")
    pred.add_argument("--model-path", default="models/doc_classifier.joblib", help="Saved joblib model")
    inp = pred.add_mutually_exclusive_group(required=True)
    inp.add_argument("--text", type=str, help="Raw document text to classify")
    inp.add_argument("--file", type=str, help="Path to text file to classify")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)

    if args.command == "compare":
        texts, labels = _load_cli_dataset(args)
        results = compare_models(
            texts,
            labels,
            ngram_range=(1, args.max_ngram),
            vectorizer_type=args.vectorizer,
        )
        print(
            f"Dataset: {len(texts)} documents, {len(set(labels))} categories "
            f"(train={results[0]['train_size']}, test={results[0]['test_size']})"
        )
        print(f"{'Model':<26} {'Acc':>8} {'Prec':>8} {'Recall':>8} {'F1':>8} {'Time(ms)':>10}")
        print("-" * 72)
        for row in results:
            print(
                f"{row['model_name']:<26} "
                f"{row['accuracy']:>8.4f} {row['precision']:>8.4f} "
                f"{row['recall']:>8.4f} {row['f1']:>8.4f} {row['elapsed_ms']:>10.2f}"
            )
        return 0

    if args.command == "train":
        texts, labels = _load_cli_dataset(args)
        x_train, x_test, y_train, y_test = train_test_split(
            texts,
            labels,
            test_size=0.25,
            random_state=RANDOM_SEED,
            stratify=labels,
        )
        pipe = build_pipeline(
            model_name=args.model,
            ngram_range=(1, args.max_ngram),
            vectorizer_type=args.vectorizer,
            random_state=RANDOM_SEED,
        )
        pipe.fit(x_train, y_train)
        metrics = evaluate(y_test, pipe.predict(x_test), labels=sorted(set(labels)))
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(pipe, out_path)
        print(
            f"Saved {MODEL_REGISTRY[normalize_model_key(args.model)]} pipeline to {out_path} | "
            f"Accuracy={metrics['accuracy']:.4f}, F1={metrics['f1']:.4f}"
        )
        return 0

    if args.command == "predict":
        model_path = Path(args.model_path)
        if not model_path.exists():
            raise FileNotFoundError(f"Saved model not found: {model_path}")
        pipe: Pipeline = joblib.load(model_path)
        if args.text is not None:
            raw_text = args.text
        else:
            file_path = Path(args.file)
            if file_path.suffix.lower() == ".pdf":
                raw_text = extract_text_from_pdf(file_path)
            else:
                raw_text = file_path.read_text(encoding="utf-8", errors="ignore")
        result = predict_with_scores(pipe, raw_text)
        print(json.dumps(result, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
