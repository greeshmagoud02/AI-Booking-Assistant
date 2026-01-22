"""
Main Streamlit application - AI Doctor Appointment Booking Assistant
"""

import streamlit as st
import sys
import os

# Add parent directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from app.chat_logic import ChatLogic
from app.booking_flow import BookingFlow
from app.rag_pipeline import RAGPipeline
from app.tools import RAGTool, BookingSaveTool, EmailTool
from app.admin_dashboard import render_admin_dashboard
from db.database import init_database

# Page configuration
st.set_page_config(
    page_title="AI Doctor Appointment Booking Assistant",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_logic" not in st.session_state:
    st.session_state.chat_logic = ChatLogic()

if "booking_flow" not in st.session_state:
    st.session_state.booking_flow = BookingFlow()

if "rag_pipeline" not in st.session_state:
    st.session_state.rag_pipeline = RAGPipeline()

if "rag_tool" not in st.session_state:
    st.session_state.rag_tool = None

if "booking_in_progress" not in st.session_state:
    st.session_state.booking_in_progress = False

if "current_intent" not in st.session_state:
    st.session_state.current_intent = None

# Initialize database
try:
    init_database()
except Exception as e:
    st.error(f"Database initialization error: {e}")

# Sidebar
with st.sidebar:
    st.title("🏥 AI Booking Assistant")
    st.markdown("---")
    
    # PDF Upload
    st.subheader("📄 Upload PDFs")
    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload PDF documents to enable RAG-based question answering"
    )
    
    if uploaded_files:
        if st.button("Process PDFs"):
            with st.spinner("Processing PDFs..."):
                status = st.session_state.rag_pipeline.process_pdfs(uploaded_files)
                if "Successfully" in status:
                    st.success(status)
                    # Initialize RAG tool
                    retriever = st.session_state.rag_pipeline.get_retriever()
                    if retriever and st.session_state.chat_logic.llm:
                        st.session_state.rag_tool = RAGTool(retriever, st.session_state.chat_logic.llm)
                else:
                    st.error(status)
    
    st.markdown("---")
    
    # Navigation
    page = st.radio(
        "Navigation",
        ["Chat", "Admin Dashboard"],
        key="nav"
    )
    
    st.markdown("---")
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.session_state.chat_logic.clear_history()
        st.session_state.booking_flow.reset()
        st.session_state.booking_in_progress = False
        st.session_state.current_intent = None
        st.rerun()

# Main content
if page == "Chat":
    st.title("💬 AI Doctor Appointment Booking Assistant")
    st.markdown("Ask questions or book an appointment!")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message to display
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Process message
        with st.chat_message("assistant"):
            response = ""
            
            # Check if booking is in progress
            if st.session_state.booking_in_progress:
                # Continue booking flow
                result = st.session_state.booking_flow.process_user_input(prompt)
                
                # Handle case where result might be None
                if result is None:
                    response = "I encountered an error processing your booking. Let's start over. What is your name?"
                    st.session_state.booking_flow.reset()
                    st.session_state.booking_in_progress = False
                else:
                    response = result.get("response", "I'm processing your request...")
                
                if result and result.get("status") == "confirmed":
                    # Save booking
                    booking_tool = BookingSaveTool()
                    save_result = booking_tool.save_booking(result["booking_data"])
                    
                    if save_result["success"]:
                        # Send mock email
                        email_tool = EmailTool()
                        email_result = email_tool.send_confirmation_email(result["booking_data"])
                        
                        response += f"\n\n✅ {save_result['message']}"
                        response += f"\n📧 {email_result['message']}"
                        response += f"\n\nYour booking ID is: {save_result['booking_id']}"
                        
                        # Reset booking flow
                        st.session_state.booking_flow.reset()
                        st.session_state.booking_in_progress = False
                        st.session_state.current_intent = None
                    else:
                        response += f"\n\n❌ {save_result['message']}"
                
                elif result and result.get("status") == "cancelled":
                    st.session_state.booking_in_progress = False
                    st.session_state.current_intent = None
                
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                st.session_state.chat_logic.add_message("user", prompt)
                st.session_state.chat_logic.add_message("assistant", response)
            
            else:
                # Detect intent
                intent = st.session_state.chat_logic.detect_intent(prompt)
                st.session_state.current_intent = intent
                
                if intent == "booking":
                    # Start booking flow
                    st.session_state.booking_in_progress = True
                    st.session_state.booking_flow.reset()
                    
                    result = st.session_state.booking_flow.process_user_input(prompt)
                    
                    # Handle case where result might be None
                    if result is None:
                        response = "I encountered an error processing your booking. Let's start over. What is your name?"
                        st.session_state.booking_flow.reset()
                    else:
                        response = result.get("response", "I'm processing your request...")
                    
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    st.session_state.chat_logic.add_message("user", prompt)
                    st.session_state.chat_logic.add_message("assistant", response)
                
                else:
                    # General query - use RAG if available
                    if st.session_state.rag_tool and st.session_state.rag_pipeline.is_ready():
                        # Use RAG
                        response = st.session_state.rag_tool.answer_query(prompt)
                    else:
                        # Use conversational LLM
                        response = st.session_state.chat_logic.generate_response(prompt)
                    
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    st.session_state.chat_logic.add_message("user", prompt)
                    st.session_state.chat_logic.add_message("assistant", response)
            
            st.rerun()

elif page == "Admin Dashboard":
    render_admin_dashboard()
