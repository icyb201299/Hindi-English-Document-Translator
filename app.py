import streamlit as st

from hindi_translator.document_io import extract_text
from hindi_translator.translation import translate_text


DIRECTION_LABELS = {
    "English to Hindi": "en-hi",
    "Hindi to English": "hi-en",
}


st.set_page_config(page_title="Hindi-English Translator", page_icon="अ", layout="wide")

st.title("Hindi-English Translator")

direction_label = st.radio("Translation direction", list(DIRECTION_LABELS), horizontal=True)
uploaded_file = st.file_uploader("Upload a PDF, DOCX, or TXT file", type=["pdf", "docx", "txt"])
pasted_text = st.text_area("Or paste text", height=220)

source_text = pasted_text.strip()
if uploaded_file is not None:
    try:
        source_text = extract_text(uploaded_file, uploaded_file.name).strip()
    except Exception as exc:
        st.error(str(exc))
        source_text = ""

translate_clicked = st.button("Translate", type="primary", disabled=not source_text)

if translate_clicked:
    with st.spinner("Translating locally..."):
        try:
            translated_text = translate_text(source_text, DIRECTION_LABELS[direction_label])
        except Exception as exc:
            st.error(str(exc))
        else:
            original_col, translated_col = st.columns(2)
            with original_col:
                st.subheader("Original")
                st.text_area("Original text", value=source_text, height=420, disabled=True)
            with translated_col:
                st.subheader("Translated")
                st.text_area("Translated text", value=translated_text, height=420, disabled=True)
                st.download_button(
                    "Download translated text",
                    data=translated_text.encode("utf-8"),
                    file_name="translated.txt",
                    mime="text/plain",
                )
