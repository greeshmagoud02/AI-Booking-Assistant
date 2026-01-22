"""
RAG, Database, and Email tools
"""

import random
from typing import Optional, Dict, List
from app.config import EMAIL_SUCCESS_RATE
from db.database import get_or_create_customer, save_booking


class RAGTool:
    """Tool for RAG-based question answering"""
    
    def __init__(self, retriever, llm):
        self.retriever = retriever
        self.llm = llm
    
    def answer_query(self, query: str) -> str:
        """
        Answer user query using RAG
        Returns answer string
        """
        try:
            docs = self.retriever.get_relevant_documents(query)
            context = "\n\n".join([d.page_content for d in docs]) if docs else "No relevant context found."
            prompt = (
                "You are a helpful medical assistant. Use the context to answer the question. "
                "If the answer is not in the context, say you don't know. "
                f"Context: {context} Question: {query} Answer:"
            )
            response = self.llm.predict(prompt).strip()
            
            # Clean up response
            if "Answer:" in response:
                response = response.split("Answer:")[-1].strip()
            
            return response if response else "I couldn't find an answer."
        except Exception as e:
            return f"I encountered an error while searching the documents: {str(e)}"


class BookingSaveTool:
    """Tool for saving bookings to database"""
    
    @staticmethod
    def save_booking(booking_data: Dict) -> Dict:
        """
        Save booking to database
        Returns dict with booking_id and success status
        """
        try:
            # Get or create customer
            customer_id = get_or_create_customer(
                name=booking_data["patient_name"],
                email=booking_data["email"],
                phone=booking_data["phone"]
            )
            
            # Save booking
            booking_id = save_booking(
                customer_id=customer_id,
                booking_type=booking_data["doctor_type"],
                date=booking_data["preferred_date"],
                time=booking_data["preferred_time"],
                status="confirmed"
            )
            
            return {
                "success": True,
                "booking_id": booking_id,
                "message": "Booking saved successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "booking_id": None,
                "message": f"Failed to save booking: {str(e)}"
            }


class EmailTool:
    """Mock email service"""
    
    @staticmethod
    def send_confirmation_email(booking_data: Dict) -> Dict:
        """
        Mock email sending
        Returns dict with success status
        """
        try:
            # Simulate email sending with success rate
            success = random.random() < EMAIL_SUCCESS_RATE
            
            if success:
                return {
                    "success": True,
                    "message": "Booking confirmed. Email sent successfully."
                }
            else:
                return {
                    "success": False,
                    "message": "Booking confirmed, but email failed."
                }
        except Exception as e:
            return {
                "success": False,
                "message": f"Email error: {str(e)}"
            }
