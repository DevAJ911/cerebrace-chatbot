from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Example medical knowledge base content
medical_text = """
A stroke occurs when the blood supply to part of your brain is interrupted or reduced, preventing brain tissue from getting oxygen and nutrients.
Common symptoms include trouble speaking, paralysis or numbness of the face, arm or leg, vision problems, headache, and trouble walking.
Immediate treatment is crucial.
"""

# Step 1: Wrap the content in a LangChain Document
doc = Document(page_content=medical_text)

# Step 2: Split the document into manageable chunks
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents([doc])

# Step 3: Embed each chunk using MiniLM
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Step 4: Create FAISS vectorstore from chunks
db = FAISS.from_documents(chunks, embedding=embeddings)

# Step 5: Save FAISS index locally
db.save_local("faiss_index")
print("✅ FAISS index built and saved to ./faiss_index")
