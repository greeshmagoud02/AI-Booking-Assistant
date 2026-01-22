"""
RAG Pipeline for PDF ingestion and retrieval
"""

import os
import tempfile
from typing import List, Optional
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from app.config import CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL


class RAGPipeline:
    """RAG pipeline for PDF processing and retrieval"""
    
    def __init__(self):
        self.vector_store: Optional[FAISS] = None
        self.retriever = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len
        )
        self.embeddings = None
        self._init_embeddings()
    
    def _init_embeddings(self):
        """Initialize embeddings model - Local Hugging Face model."""
        # Don't initialize immediately - do it lazily when needed
        self.embeddings = None
        self._embeddings_initialized = False
    
    def _ensure_embeddings(self):
        """Lazily initialize embeddings when needed."""
        if self._embeddings_initialized:
            return self.embeddings is not None
        
        self._embeddings_initialized = True
        
        try:
            print(f"Loading embeddings model: {EMBEDDING_MODEL}")
            print("This may take a minute on first run...")
            
            # Try using the new langchain-huggingface package first
            try:
                from langchain_huggingface import HuggingFaceEmbeddings as HFEmbeddings
                self.embeddings = HFEmbeddings(
                    model_name=EMBEDDING_MODEL,
                    model_kwargs={'device': 'cpu'}
                )
                print(f"Embeddings model initialized successfully: {EMBEDDING_MODEL}")
                return True
            except ImportError:
                # Fall back to langchain_community
                pass
            
            # Try importing sentence-transformers first
            try:
                import sentence_transformers
            except ImportError:
                print("Installing sentence-transformers...")
                import subprocess
                import sys
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "sentence-transformers", "--quiet"], 
                                         timeout=120)
                    import sentence_transformers
                except Exception as install_error:
                    print(f"Could not install sentence-transformers: {install_error}")
                    return False
            
            # Use local sentence-transformers model (no API key needed)
            self.embeddings = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'}  # Use CPU
            )
            print(f"Embeddings model initialized successfully: {EMBEDDING_MODEL}")
            return True
        except Exception as e:
            print(f"Warning: Could not initialize embeddings: {e}")
            print("Trying alternative embedding method...")
            # Try using a simpler fallback
            try:
                # Use a lightweight embedding model
                self.embeddings = HuggingFaceEmbeddings(
                    model_name="paraphrase-MiniLM-L3-v2",  # Smaller, more compatible model
                    model_kwargs={'device': 'cpu'}
                )
                print("Alternative embeddings model initialized")
                return True
            except Exception as e2:
                print(f"Could not initialize alternative embeddings: {e2}")
                import traceback
                traceback.print_exc()
                self.embeddings = None
                return False
    
    def process_pdfs(self, uploaded_files: List) -> str:
        """
        Process uploaded PDF files
        Returns status message
        """
        if not uploaded_files:
            return "No PDF files provided"
        
        # Try to initialize embeddings if not already done
        if not self._embeddings_initialized:
            self._ensure_embeddings()
        
        if not self.embeddings:
            return "Embeddings model not initialized. The model may still be downloading. Please wait a moment and try again, or check the console for errors. If the error persists, try restarting the app."
        
        all_documents = []
        
        try:
            # Process each PDF
            for uploaded_file in uploaded_files:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(uploaded_file.read())
                    tmp_path = tmp_file.name
                
                try:
                    # Load PDF
                    loader = PyPDFLoader(tmp_path)
                    documents = loader.load()
                    all_documents.extend(documents)
                except Exception as e:
                    return f"Error loading PDF {uploaded_file.name}: {str(e)}"
                finally:
                    # Clean up temp file
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
            
            if not all_documents:
                return "No text extracted from PDFs"
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(all_documents)
            
            # Create or update vector store
            if self.vector_store is None:
                # Create new vector store
                self.vector_store = FAISS.from_documents(chunks, self.embeddings)
            else:
                # Add to existing vector store
                self.vector_store.add_documents(chunks)
            
            # Create retriever
            self.retriever = self.vector_store.as_retriever(
                search_kwargs={"k": 3}  # Retrieve top 3 relevant chunks
            )
            
            return f"Successfully processed {len(uploaded_files)} PDF(s) with {len(chunks)} chunks"
        
        except Exception as e:
            return f"Error processing PDFs: {str(e)}"
    
    def get_retriever(self):
        """Get the retriever for RAG queries"""
        return self.retriever
    
    def is_ready(self) -> bool:
        """Check if RAG pipeline is ready"""
        return self.retriever is not None
