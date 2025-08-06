import streamlit as st
import requests

# Set page config
st.set_page_config(
    page_title="Cerebrace - Stroke Assistant",
    page_icon="🧠",
    layout="centered"
)

# ----- CSS Styling -----
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(to right, #e6f7f2, #ffffff);
        font-family: 'Segoe UI', sans-serif;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #116d5e;
    }
    .stTextInput > div > input,
    .stTextArea > div > textarea {
        background-color: #f5fff9;
        border: 2px solid #61c0a8;
        border-radius: 8px;
        padding: 0.5rem;
        color: #111;
    }
    .stButton > button {
        background-color: #2e8b57;
        color: white;
        font-weight: bold;
        padding: 0.5rem 1rem;
        border-radius: 10px;
    }
    .answer-box {
        background-color: #e1f5ec;
        padding: 1rem;
        margin-top: 1rem;
        border-left: 5px solid #2e8b57;
        border-radius: 8px;
        font-size: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# ---- UI Content ---
st.title("🧠 Cerebrace")
st.markdown("### Your AI companion for **Cardioembolic Stroke** care.")

st.markdown("---")

# Input field
question = st.text_input("📝 Ask a medical question:")
file = st.file_uploader("📎 Upload a file (Image, PDF, or CSV)", type=["jpg", "jpeg", "png", "pdf", "csv"])

# Button
if st.button("Ask Cerebrace"):
    if not question and not file:
        st.warning("⚠️ Please enter a question or upload a file.")
    else:
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/api/ask/",
                    data={"question": question},
                    files={"file": file} if file else None
                )

                try:
                    data = response.json()
                except ValueError:
                    st.error("❌ Response was not JSON.")
                    st.text(response.text)
                    st.stop()

                if response.status_code == 200:
                    st.success("✅ Answer Received")
                    st.markdown(
                        f"<div class='answer-box'>"
                        f"<strong>Question:</strong> {data.get('question', 'N/A')}<br><br>"
                        f"<strong>Answer:</strong> {data.get('answer', 'No answer provided.')}"
                        f"</div>", unsafe_allow_html=True
                    )
                else:
                    st.error(data.get("error", "❌ An error occurred."))

            except requests.exceptions.ConnectionError:
                st.error("🔌 Cannot connect to the backend. Is Django running?")
