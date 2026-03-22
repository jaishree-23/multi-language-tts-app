import os
import string
import PyPDF2
from gtts import gTTS
from docx import Document
import streamlit as st
from io import BytesIO
import time
def remove_punctuation(text):
    translator = str.maketrans('', '', string.punctuation)
    return text.translate(translator)
def split_text_into_chunks(text, chunk_size=5000):
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]
def text_to_speech(text_chunks, lang='en', playback_speed=1.0):
    combined_audio = BytesIO()
    for chunk in text_chunks:
        if chunk.strip():
            tts = gTTS(text=chunk, lang=lang, slow=playback_speed < 1.0)
            tts_audio = BytesIO()
            tts.write_to_fp(tts_audio)
            tts_audio.seek(0)
            combined_audio.write(tts_audio.read()) 
        time.sleep(1)  
    combined_audio.seek(0)
    return combined_audio
def detect_language(text):
    keywords = {
        'ta': "தமிழ்", 
        'hi': "हिंदी", 
        'bn': "বাংলা", 
        'gu': "ગુજરાતી",
        'kn': "ಕನ್ನಡ", 
        'ml': "മലയാളം", 
        'mr': "मराठी", 
        'ne': "नेपाली",
        'or': "ଓଡ଼ିଆ", 
        'pa': "ਪੰਜਾਬੀ", 
        'te': "తెలుగు", 
    }
    for lang, keyword in keywords.items():
        if keyword in text:
            return lang
    return 'en'
def process_pdf(file):
    pdfreader = PyPDF2.PdfReader(file)
    full_text = ""
    for page_num in range(len(pdfreader.pages)):
        page = pdfreader.pages[page_num]
        text = page.extract_text()
        if text:
            full_text += text
    return full_text
def process_docx(file):
    doc = Document(file)
    full_text = ""
    for para in doc.paragraphs:
        full_text += para.text + '\n'
    return full_text
st.title("E-Book to Audio Converter 🎧")
st.image("D:/project folder/headphones_girl.gif", caption="Enjoy listening to your e-books!", width=400)
file_type = st.radio("Select File Type:", ("PDF", "Word Document"))
uploaded_file = st.file_uploader(f"Upload {file_type} file", type=['pdf', 'docx'])
playback_speed = st.slider("Playback Speed", 0.5, 2.0, 1.0)
if uploaded_file:
    if file_type == "PDF":
        full_text = process_pdf(uploaded_file)
    else:
        full_text = process_docx(uploaded_file)
    st.text_area("Extracted Text", full_text)
    lang = detect_language(full_text)
    st.write(f"Detected Language: {lang}")
    text_chunks = split_text_into_chunks(full_text)
    if st.button("Play Audio"):
        audio_file = text_to_speech(text_chunks, lang, playback_speed)
        st.audio(audio_file, format="audio/mp3")
    audio_file = text_to_speech(text_chunks, lang, playback_speed)
    st.download_button("Download Audio", audio_file, file_name="audio.mp3", mime="audio/mpeg")
