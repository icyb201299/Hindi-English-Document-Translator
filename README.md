# Hindi-English Document Translator

A local Streamlit web app for translating English to Hindi and Hindi to English from pasted text or uploaded `.pdf`, `.docx`, and `.txt` files.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
streamlit run app.py
```

The first translation downloads the selected Hugging Face model into the local cache:

- `Helsinki-NLP/opus-mt-en-hi` for English to Hindi
- `Helsinki-NLP/opus-mt-hi-en` for Hindi to English

Uploaded documents are extracted as plain text. The first version downloads translated output as `translated.txt` and does not preserve PDF or DOCX formatting.

## Test

```powershell
python -m unittest discover -s tests -v
```
