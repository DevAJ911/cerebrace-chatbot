from chatbot.utils.risk_logic import check_for_risk
from chatbot.utils.alerts import notify_family

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser

import os
import pytesseract
from PIL import Image
import pandas as pd
import fitz  # PyMuPDF
import requests
import socket

from langchain.docstore.document import Document
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.prompts import PromptTemplate


# OCR setup
pytesseract.pytesseract.tesseract_cmd = r"C:\\Users\\anshu\\AppData\\Roaming\\Microsoft\\Windows\\Start Menu\\Programs\\Python 3.13\\tesseract-5.5.1\\tesseract.exe"

# --- Query Gemma 3n via Ollama ---
def query_gemma_3n(prompt):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "gemma3n:e2b",
                "prompt": prompt,
                "stream": False
            },
            timeout=30
        )
        if response.status_code == 200:
            return response.json().get("response", "").strip()
        else:
            return f"Error from Gemma 3n: {response.text}"
    except requests.exceptions.RequestException as e:
        return f"Failed to connect to local Ollama: {str(e)}"

class AskAPIView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def extract_text(self, file):
        try:
            if file.name.endswith(('.jpg', '.jpeg', '.png')):
                image = Image.open(file)
                return pytesseract.image_to_string(image, lang='eng+spa+fra+ita')
            elif file.name.endswith('.pdf'):
                doc = fitz.open(stream=file.read(), filetype="pdf")
                return "\n".join([page.get_text() for page in doc])
            elif file.name.endswith('.csv'):
                df = pd.read_csv(file)
                return df.to_string(index=False)
        except Exception as e:
            return f"[File parsing error: {e}]"
        return None

    def post(self, request):
        question = request.data.get("question", "")
        uploaded_file = request.FILES.get("file", None)

        if uploaded_file:
            file_text = self.extract_text(uploaded_file)
            if not file_text:
                return Response({"error": "Unsupported or empty file."}, status=400)
            question += "\n" + file_text

        if not question.strip():
            return Response({"error": "No input provided."}, status=400)

        # --- Risk logic ---
        try:
            risk = check_for_risk(question)
            if risk.get("ef_risk"):
                notify_family(
                    message=f"Critical health alert! Ejection fraction detected: {risk['ef_value']}%",
                    patient_id="DemoPatient001"
                )
        except Exception as e:
            return Response({"error": f"Risk detection failed: {str(e)}"}, status=500)

        # --- Load FAISS & Embeddings ---
        try:
            embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
            db = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
            retriever = db.as_retriever()
        except Exception as e:
            return Response({"error": f"Vectorstore error: {str(e)}"}, status=500)

        # --- Query Gemma 3n with retrieved context ---
        try:
            context_docs = retriever.get_relevant_documents(question)
            context = "\n".join([doc.page_content for doc in context_docs])

            prompt = f"""You are a helpful medical assistant. Use the following medical context to answer the user's question.

Context:
{context}

Question:
{question}

Helpful Answer:"""

            full_answer = query_gemma_3n(prompt)

            if "Helpful Answer:" in full_answer:
                answer = full_answer.split("Helpful Answer:")[-1].strip()
            else:
                answer = full_answer.strip()

            if not answer:
                answer = "I'm sorry, I couldn't find a relevant medical answer to your question."

        except Exception as e:
            return Response({"error": f"LLM QA error: {str(e)}"}, status=500)

        return Response({
            "question": question,
            "answer": answer
        })
