import streamlit as st
import PyPDF2
import io
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

st.set_page_config(page_title="AI PDF Translator", page_icon="🌍", layout="centered")

st.title("AI PDF Translator (English ➝ Arabic)")
st.markdown("Upload your PDF and get a high-quality Arabic translation directly on the page!")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])
translate = st.button("Translate to Arabic")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    pages_text = []
    for page in pdf_reader.pages:
        pages_text.append(page.extract_text() or "")
    return pages_text

if translate and uploaded_file:
    try:
        # Lire le contenu du PDF original
        pages_text = extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
        print("pages_text")
        print(pages_text)

        if not any(pages_text):
            st.error("The PDF seems to have no extractable text.")
            st.stop()

        # Créer le modèle avec la clé API
        model = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash", 
            temperature=0.2,
            api_key=GOOGLE_API_KEY  # ✅ évite l’erreur ADC
        )

        translated_pages = []
        progress_bar = st.progress(0)
        
        for i, page_text in enumerate(pages_text, start=1):
            if page_text.strip():
                prompt = f"""Translate the following text into clear, formal Modern Standard Arabic (العربية الفصحى).  
                            Requirements:
                            1. Preserve the original meaning and nuances with high accuracy.  
                            2. Maintain the logical flow and structure of the original text.  
                            3. Use smooth, natural phrasing in Arabic that feels like it was originally written in Arabic.  
                            4. Avoid literal, word-by-word translation — prioritize sense and readability.  
                            5. Keep the formatting and paragraph structure consistent with the source.  

                            Text to translate:
                            {page_text}
                            """
                response = model.invoke(prompt)
                translated_pages.append(response.content)
            else:
                translated_pages.append("")  # page vide

            progress_bar.progress(i / len(pages_text))
        print("translated txt")
        print(translated_pages)
        st.success("✅ Translation completed!")

        # 🔹 Affichage page par page
        for i, page in enumerate(translated_pages, start=1):
            st.subheader(f"📄 Page {i}")
            st.write(page)

    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
