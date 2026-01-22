"""
Configuration constants and settings for the AI Booking Assistant
"""

import os

# LLM Configuration - Local Flan-T5
LLM_PROVIDER = "local"
LOCAL_MODEL_NAME = "google/flan-t5-base"  # Lightweight, runs on CPU
MAX_TOKENS = 512
TEMPERATURE = 0.7
# No API key needed for local models


# RAG Configuration
CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
# Embeddings via Hugging Face (no API key needed for this model)
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Chat Configuration
MAX_MESSAGES = 25  # Keep last 25 messages only

# Booking Fields
REQUIRED_BOOKING_FIELDS = [
    "patient_name",
    "email",
    "phone",
    "doctor_type",
    "preferred_date",
    "preferred_time"
]

# Booking Intent Keywords
BOOKING_INTENT_KEYWORDS = [
    "book", "appointment", "schedule", "consultation",
    "see a doctor", "make an appointment", "book a slot",
    "reserve", "booking", "appoint"
]

# Database
DB_PATH = "db/appointments.db"

# Email Mock
EMAIL_SUCCESS_RATE = 0.9  # 90% success rate for mock email
