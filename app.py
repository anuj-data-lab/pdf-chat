import streamlit as st
import google.generativeai as genai
import fitz
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

st.title("📄 Chat with a PDF")
st.write("Upload any PDF and ask question about it")

uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

if uploaded_file is not None:
    pdf_document = fitz.open(stream=uploaded_file.read(), filetype="pdf")

    text = ""
    for page in pdf_document:
        text += page.get_text()
    
    st.success(f"PDF loaded! {len(pdf_document)} pages, {len(text)} characters extracted.")
    st.write("---")

    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Show chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    
    question = st.chat_input("Ask anything about this PDF:")
    
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        
        history = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.messages])
        
        prompt = f"""
        Here is the content of a PDF document:
        {text}
        
        Chat history so far:
        {history}
        
        Answer the latest question based only on the document.
        If the answer is not in the document, say "I couldn't find that in the document."
        """
        
        model = genai.GenerativeModel("gemini-2.5-flash-lite")
        response = model.generate_content(prompt)
        
        st.session_state.messages.append({"role": "assistant", "content": response.text})
        st.rerun()