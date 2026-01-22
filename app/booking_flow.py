"""
Booking flow with multi-turn conversation and slot filling
"""

import re
from typing import Dict, Optional, List
from datetime import datetime
from app.config import REQUIRED_BOOKING_FIELDS


class BookingFlow:
    """Manages booking conversation flow and slot filling"""
    
    def __init__(self):
        self.booking_data: Dict = {}
        self.current_field: Optional[str] = None
        self.confirmation_pending: bool = False
    
    def reset(self):
        """Reset booking flow"""
        self.booking_data = {}
        self.current_field = None
        self.confirmation_pending = False
    
    def get_missing_fields(self) -> List[str]:
        """Get list of missing required fields"""
        return [field for field in REQUIRED_BOOKING_FIELDS if field not in self.booking_data]
    
    def is_complete(self) -> bool:
        """Check if all required fields are collected"""
        return len(self.get_missing_fields()) == 0
    
    def extract_field_from_input(self, field: str, user_input: str) -> Optional[str]:
        """Try to extract field value from user input"""
        user_lower = user_input.lower()
        
        if field == "patient_name":
            # Extract name (simple heuristic: take first 2-3 words)
            words = user_input.strip().split()
            if len(words) >= 1:
                return " ".join(words[:3])
        
        elif field == "email":
            # Extract email using regex
            email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
            match = re.search(email_pattern, user_input)
            if match:
                return match.group()
        
        elif field == "phone":
            # Extract phone number (digits only)
            phone_pattern = r'\b\d{10,}\b'
            match = re.search(phone_pattern, user_input)
            if match:
                return match.group()
        
        elif field == "doctor_type":
            # Common doctor types
            doctor_types = ["general", "cardiologist", "dermatologist", "pediatrician", 
                          "orthopedic", "neurologist", "psychiatrist", "dentist"]
            for doc_type in doctor_types:
                if doc_type in user_lower:
                    return doc_type.title()
            # If not found, take user input as is
            return user_input.strip()
        
        elif field == "preferred_date":
            # Try to extract date (YYYY-MM-DD format)
            date_pattern = r'\b\d{4}-\d{2}-\d{2}\b'
            match = re.search(date_pattern, user_input)
            if match:
                return match.group()
            # Try other formats
            date_pattern2 = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b'
            match = re.search(date_pattern2, user_input)
            if match:
                date_str = match.group()
                # Try to convert to YYYY-MM-DD
                try:
                    if '/' in date_str:
                        parts = date_str.split('/')
                        if len(parts) == 3:
                            return f"{parts[2]}-{parts[0].zfill(2)}-{parts[1].zfill(2)}"
                except:
                    pass
        
        elif field == "preferred_time":
            # Extract time (HH:MM format)
            time_pattern = r'\b\d{1,2}:\d{2}\b'
            match = re.search(time_pattern, user_input)
            if match:
                time_str = match.group()
                # Ensure HH:MM format
                parts = time_str.split(':')
                if len(parts) == 2:
                    return f"{parts[0].zfill(2)}:{parts[1]}"
        
        return None
    
    def validate_field(self, field: str, value: str):
        """Validate field value. Returns (is_valid, error_message)"""
        if field == "email":
            email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'
            if not re.match(email_pattern, value):
                return False, "Please provide a valid email address (e.g., user@example.com)"
        
        elif field == "phone":
            if not re.match(r'^\d{10,}$', value.replace('-', '').replace(' ', '')):
                return False, "Please provide a valid phone number (at least 10 digits)"
        
        elif field == "preferred_date":
            try:
                datetime.strptime(value, "%Y-%m-%d")
                # Check if date is in the future
                if datetime.strptime(value, "%Y-%m-%d").date() < datetime.now().date():
                    return False, "Please select a future date"
            except ValueError:
                return False, "Please provide date in YYYY-MM-DD format (e.g., 2024-12-25)"
        
        elif field == "preferred_time":
            try:
                datetime.strptime(value, "%H:%M")
            except ValueError:
                return False, "Please provide time in HH:MM format (e.g., 14:30)"
        
        return True, None
    
    def process_user_input(self, user_input: str) -> Dict:
        """
        Process user input in booking flow
        Returns dict with:
        - response: str (message to show user)
        - status: str ('collecting', 'complete', 'confirmed', 'cancelled')
        - booking_data: dict (current booking data)
        """
        user_lower = user_input.lower().strip()
        
        # Check for cancellation
        if any(word in user_lower for word in ["cancel", "stop", "nevermind", "no thanks"]):
            self.reset()
            return {
                "response": "Booking cancelled. How can I help you today?",
                "status": "cancelled",
                "booking_data": {}
            }
        
        # Check for confirmation
        if self.confirmation_pending:
            if any(word in user_lower for word in ["yes", "confirm", "correct", "proceed", "ok", "okay"]):
                return {
                    "response": "Great! Processing your booking...",
                    "status": "confirmed",
                    "booking_data": self.booking_data.copy()
                }
            elif any(word in user_lower for word in ["no", "incorrect", "wrong", "change"]):
                self.confirmation_pending = False
                return {
                    "response": "No problem! Let me collect the details again. What is your name?",
                    "status": "collecting",
                    "booking_data": self.booking_data.copy()
                }
        
        # Extract missing fields
        missing_fields = self.get_missing_fields()
        
        if not missing_fields:
            # All fields collected, show summary and ask for confirmation
            summary = self._generate_summary()
            self.confirmation_pending = True
            return {
                "response": f"Please confirm your booking details:\n\n{summary}\n\nIs this correct? (Yes/No)",
                "status": "complete",
                "booking_data": self.booking_data.copy()
            }
        
        # Try to extract current field from input
        current_field = missing_fields[0]
        extracted_value = self.extract_field_from_input(current_field, user_input)
        
        if extracted_value:
            # Validate extracted value
            is_valid, error_msg = self.validate_field(current_field, extracted_value)
            if is_valid:
                self.booking_data[current_field] = extracted_value
                # Move to next field
                remaining = self.get_missing_fields()
                if remaining:
                    next_prompt = self._get_field_prompt(remaining[0])
                    return {
                        "response": f"Got it! {next_prompt}",
                        "status": "collecting",
                        "booking_data": self.booking_data.copy()
                    }
                else:
                    # All fields collected, show summary and ask for confirmation
                    summary = self._generate_summary()
                    self.confirmation_pending = True
                    return {
                        "response": f"Please confirm your booking details:\n\n{summary}\n\nIs this correct? (Yes/No)",
                        "status": "complete",
                        "booking_data": self.booking_data.copy()
                    }
            else:
                return {
                    "response": f"{error_msg}\n{self._get_field_prompt(current_field)}",
                    "status": "collecting",
                    "booking_data": self.booking_data.copy()
                }
        else:
            # Couldn't extract, ask directly
            return {
                "response": self._get_field_prompt(current_field),
                "status": "collecting",
                "booking_data": self.booking_data.copy()
            }
    
    def _get_field_prompt(self, field: str) -> str:
        """Get prompt for asking a field"""
        prompts = {
            "patient_name": "What is your name?",
            "email": "What is your email address?",
            "phone": "What is your phone number?",
            "doctor_type": "What type of doctor or service do you need? (e.g., General Physician, Cardiologist, etc.)",
            "preferred_date": "What is your preferred date? (Please provide in YYYY-MM-DD format, e.g., 2024-12-25)",
            "preferred_time": "What is your preferred time? (Please provide in HH:MM format, e.g., 14:30)"
        }
        return prompts.get(field, f"Please provide {field}")
    
    def _generate_summary(self) -> str:
        """Generate booking summary"""
        return f"""
Name: {self.booking_data.get('patient_name', 'N/A')}
Email: {self.booking_data.get('email', 'N/A')}
Phone: {self.booking_data.get('phone', 'N/A')}
Doctor/Service: {self.booking_data.get('doctor_type', 'N/A')}
Date: {self.booking_data.get('preferred_date', 'N/A')}
Time: {self.booking_data.get('preferred_time', 'N/A')}
"""
