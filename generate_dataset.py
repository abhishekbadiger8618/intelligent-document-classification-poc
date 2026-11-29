"""Generate a realistic benchmark document dataset without duplicate templates.

Each document combines distinct domain clauses, entities, and occasional
cross-category phrasing (e.g., billing disputes in support, contract terms in
reports) so train/test splits show genuine model differentiation, confusion
matrices, and misclassified examples for error analysis.
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

CATEGORY_POOLS: dict[str, dict[str, list[str]]] = {
    "invoice": {
        "openers": [
            "Tax Invoice #INV-{id} issued for",
            "Commercial Billing Statement #{id} covering",
            "Accounts Payable Remittance Notice #{id} for",
            "Monthly Subscription Receipt #{id} regarding",
            "Vendor Settlement Voucher #{id} billed for",
        ],
        "bodies": [
            "cloud hosting compute hours, storage tiers, and API bandwidth fees",
            "annual enterprise software license renewal and support retainer",
            "milestone delivery for NLP model annotation and consulting hours",
            "office workstation hardware leasing and freight logistics charges",
            "quarterly audit compliance software seats and onboarding services",
        ],
        "closers": [
            "Subtotal ${amt} plus 18% GST. Net payable within 15 days via NEFT.",
            "Total amount due ${amt}. Reference PO-{po} on wire transfer.",
            "Card billed ${amt}. Downloadable tax receipt for expense filing.",
            "Balance due ${amt} on receipt. Section 194C TDS applicable.",
            "Adjusted credit note applied; remaining payable balance ${amt}.",
        ],
    },
    "resume": {
        "openers": [
            "Curriculum Vitae —",
            "Candidate Profile:",
            "Engineering Resume Summary:",
            "Graduate Applicant CV:",
            "Technical Portfolio & Bio:",
        ],
        "bodies": [
            "B.Tech Computer Science student skilled in Python, scikit-learn, NLTK, pandas, and SQL",
            "Machine Learning developer experienced in TF-IDF pipelines, cross-validation, and Flask APIs",
            "Data Analyst proficient in statistical modeling, exploratory analysis, and dashboard reporting",
            "Backend engineer building REST endpoints, automated unittest suites, and Docker workflows",
            "AI intern who implemented document classification, stemming, and confusion matrix evaluation",
        ],
        "closers": [
            "Seeking full-time AI engineering role in Bengaluru. GitHub projects linked.",
            "Completed academic capstone on automated ticket triage and text preprocessing.",
            "Strong foundation in data structures, probability, and ethical AI practices.",
            "Collaborated with mentors on reproducible experiments and technical documentation.",
            "Available immediately for onsite software and machine learning roles.",
        ],
    },
    "legal": {
        "openers": [
            "Mutual Non-Disclosure Agreement:",
            "Master Services Contract Clause:",
            "Software End-User License Terms:",
            "Commercial Lease & Compliance Deed:",
            "Data Processing Addendum Notice:",
        ],
        "bodies": [
            "receiving party shall protect confidential proprietary specifications for three years",
            "contractor aggregate liability shall not exceed total fees paid under this agreement",
            "licensor grants non-exclusive rights and strictly prohibits reverse engineering",
            "processor must implement technical safeguards and report security incidents within 48 hours",
            "intellectual property created during engagement vests solely with the commissioning entity",
        ],
        "closers": [
            "Governed by the laws of Karnataka with arbitration seated in Bengaluru.",
            "Termination requires thirty days written notice prior to renewal date.",
            "Warranties disclaimer and indemnification obligations survive contract expiry.",
            "Breach remedies include injunctive relief under applicable statutory code.",
            "Authorized signatories confirm binding acceptance of covenants herein.",
        ],
    },
    "support": {
        "openers": [
            "Helpdesk Ticket #{id}:",
            "Urgent Customer Escalation #{id}:",
            "Service Desk Bug Report #{id}:",
            "User Assistance Inquiry #{id}:",
            "Incident Alert #{id}:",
        ],
        "bodies": [
            "user cannot log into dashboard after password reset and sees HTTP 403 error",
            "monthly billing PDF fails to export and browser spinner hangs indefinitely",
            "Python client throws SSL verification failure behind corporate firewall proxy",
            "file upload endpoint times out when processing CSV batches over 10 MB",
            "payment was deducted for renewal yet portal status still shows overdue",
        ],
        "closers": [
            "Priority High. Please investigate server logs and reply with workaround.",
            "Reproducible on Chrome desktop; customer waiting for account unlock.",
            "Attached stack trace and request ID for engineering triage team.",
            "Need step-by-step troubleshooting guide or hotfix before end of day.",
            "Duplicate alert emails are also firing whenever status changes to resolved.",
        ],
    },
    "report": {
        "openers": [
            "Monthly Operations Summary:",
            "Quarterly AI Audit Brief:",
            "Experiment Log #{id}:",
            "Engineering Postmortem Note:",
            "Internship Progress Review:",
        ],
        "bodies": [
            "evaluated Naive Bayes, Logistic Regression, Linear SVM, and Random Forest on held-out split",
            "observed noisy email headers causing overlap between support tickets and billing notices",
            "compared unigram and bigram TF-IDF features using 3-fold stratified cross-validation",
            "documented pipeline limitations on scanned PDFs lacking OCR and imbalanced categories",
            "verified only public authorized datasets were used with zero personal data retained",
        ],
        "closers": [
            "Recommended GridSearchCV regularization tuning and ongoing mentor review.",
            "Latency improved after caching serialized joblib artifacts in memory.",
            "Macro F1-score highlighted minority-class weaknesses hidden by raw accuracy.",
            "Next milestone focuses on transformer embeddings and error analysis.",
            "All metrics recorded reproducibly with fixed random seed 42.",
        ],
    },
}

CROSS_DOMAIN_HINTS = [
    "",
    "",
    "",
    " Reference billing invoice terms and customer account ID for follow-up.",
    " Includes contract compliance notes and technical documentation summary.",
    " Ticket logged after reviewing project report and candidate access logs.",
]


def build_dataset(output_path: Path, samples_per_class: int = 40, seed: int = 42) -> int:
    rng = random.Random(seed)
    rows: list[tuple[str, str]] = []
    seen: set[str] = set()

    for label, pool in CATEGORY_POOLS.items():
        count = 0
        attempts = 0
        while count < samples_per_class and attempts < 500:
            attempts += 1
            text = (
                f"{rng.choice(pool['openers'])} "
                f"{rng.choice(pool['bodies'])}. "
                f"{rng.choice(pool['closers'])}"
                f"{rng.choice(CROSS_DOMAIN_HINTS)}"
            ).format(
                id=rng.randint(1000, 9999),
                amt=rng.randint(150, 14500),
                po=rng.randint(200, 999),
            )
            if text not in seen:
                seen.add(text)
                rows.append((text, label))
                count += 1

    rng.shuffle(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "label"])
        writer.writerows(rows)
    return len(rows)


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "documents_dataset.csv"
    total = build_dataset(out)
    print(f"Generated {total} unique documents at {out}")
