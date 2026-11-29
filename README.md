# Intelligent Document Classification System (POC)

Educational prototype developed for the Artificial Intelligence Internship at **Alpha Innovation Private Limited** (Garden City University, B.Tech CS — Abhishek Siddanna Badiger, Reg. No. `23BTCE103`).

## Quick Start (Double-Click)

Double-click **`start_dev_server.bat`** in `d:\intern` to:
1. Verify/set up `.venv` and install dependencies from `requirements.txt`
2. Generate `data/documents_dataset.csv` if missing
3. Run all 8 automated unit tests (`test_doc_classifier.py`)
4. Launch the Flask dev server with auto-reload at `http://127.0.0.1:5000` and open it in your browser

## CLI Usage (`doc_classifier.py`)

```bat
.venv\Scripts\python.exe doc_classifier.py compare --sample
.venv\Scripts\python.exe doc_classifier.py compare --csv data\documents_dataset.csv
.venv\Scripts\python.exe doc_classifier.py train --csv data\documents_dataset.csv --model lr --output models\doc_classifier.joblib
.venv\Scripts\python.exe doc_classifier.py predict --model-path models\doc_classifier.joblib --text "Tax invoice billing statement amount due 500 USD"
```

## Automated Unit Tests

```bat
.venv\Scripts\python.exe -m unittest test_doc_classifier.py -v
```
