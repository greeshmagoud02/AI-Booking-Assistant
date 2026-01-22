"""
Main entry point for the AI Doctor Appointment Booking Assistant
Run this file with: streamlit run main.py
"""

import streamlit.web.cli as stcli
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the main app
from app.main import *

if __name__ == "__main__":
    # This file serves as the entry point
    # Run with: streamlit run main.py
    pass
