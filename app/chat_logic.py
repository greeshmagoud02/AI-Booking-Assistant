"""
Chat logic with intent detection and conversation memory
"""

import re
from typing import Dict, List, Optional

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_community.llms import HuggingFacePipeline

from app.config import (
    BOOKING_INTENT_KEYWORDS,
    LOCAL_MODEL_NAME,
    MAX_TOKENS,
    TEMPERATURE,
    MAX_MESSAGES,
)


class ChatLogic:
    """Handles chat logic, intent detection, and conversation memory"""

    def __init__(self):
        self.llm = None
        self.messages: List = []
        self._init_llm()

    def _init_llm(self):
        """Initialize local Flan-T5 model using LangChain wrapper."""
        try:
            print(f"Loading local model: {LOCAL_MODEL_NAME}")
            print("This may take a minute on first run...")
            
            # Try importing transformers
            try:
                from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
                from transformers import pipeline as hf_pipeline
            except ImportError:
                print("ERROR: transformers not installed. Installing now...")
                import subprocess
                import sys
                subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "transformers", "torch"])
                from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
                from transformers import pipeline as hf_pipeline
            
            tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_NAME)
            model = AutoModelForSeq2SeqLM.from_pretrained(LOCAL_MODEL_NAME)
            
            pipe = hf_pipeline(
                "text2text-generation",
                model=model,
                tokenizer=tokenizer,
                max_length=MAX_TOKENS,
                temperature=TEMPERATURE,
            )
            
            self.llm = HuggingFacePipeline(pipeline=pipe)
            print(f"Local LLM initialized successfully: {LOCAL_MODEL_NAME}")

        except Exception as e:
            print(f"Could not initialize local LLM: {e}")
            import traceback
            traceback.print_exc()
            # Create a simple fallback LLM that at least responds
            self.llm = SimpleFallbackLLM()

    def _simple_response(self, user_input: str) -> str:
        """Simple fallback response generator"""
        user_lower = user_input.lower()
        if any(word in user_lower for word in ["hi", "hello", "hey"]):
            return "Hello! How can I help you today? You can ask me questions or book an appointment."
        elif any(word in user_lower for word in ["book", "appointment", "schedule"]):
            return "I'd be happy to help you book an appointment! Let me collect some details. What is your name?"
        else:
            return "I'm here to help! You can ask me questions about our services or book an appointment. How can I assist you?"

    def detect_intent(self, user_input: str) -> str:
        """
        Detect user intent: 'booking' or 'general'
        """
        user_lower = user_input.lower()

        # 1️⃣ Keyword-based detection (fast + reliable)
        for keyword in BOOKING_INTENT_KEYWORDS:
            if keyword in user_lower:
                return "booking"

        # 2️⃣ LLM-based detection (fallback)
        if self.llm:
            try:
                prompt = f"Determine if the user wants to book an appointment or is asking a general question. User input: {user_input}. Respond with only one word: booking or general"
                response = self.llm.predict(prompt).strip().lower()

                if "booking" in response:
                    return "booking"

            except Exception:
                pass

        return "general"

    def add_message(self, role: str, content: str):
        """Add message to conversation history"""
        if role == "user":
            self.messages.append(HumanMessage(content=content))
        elif role == "assistant":
            self.messages.append(AIMessage(content=content))

        # Keep only last MAX_MESSAGES
        if len(self.messages) > MAX_MESSAGES:
            self.messages = self.messages[-MAX_MESSAGES:]

    def get_conversation_history(self) -> List:
        """Get conversation history"""
        return self.messages

    def generate_response(self, user_input: str, context: Optional[str] = None) -> str:
        """
        Generate conversational response.
        Uses RAG context if provided.
        """
        if not self.llm:
            return self._simple_response(user_input)

        try:
            history_text = self._history_to_text()
            context_block = f"Context:\n{context}\n\n" if context else ""

            prompt = (
                "You are a helpful AI assistant for a medical clinic. "
                "Use the context if available. If you don't know the answer, say you don't know. "
                "Be friendly, professional, and concise. "
                f"{context_block}"
                f"Conversation so far: {history_text} "
                f"User: {user_input} Assistant:"
            )

            response = self.llm.predict(prompt).strip()
            
            # Clean up response (remove prompt if it was included)
            if "Assistant:" in response:
                response = response.split("Assistant:")[-1].strip()
            
            return response if response else "I'm sorry, I couldn't generate a response."

        except Exception as e:
            return f"I encountered an error while generating a response: {str(e)}"

    def clear_history(self):
        """Clear conversation history"""
        self.messages = []

    def _history_to_text(self) -> str:
        """Convert stored messages to plain text for the LLM."""
        parts = []
        for msg in self.messages:
            role = "User" if isinstance(msg, HumanMessage) else "Assistant"
            parts.append(f"{role}: {msg.content}")
        return "\n".join(parts)


class SimpleFallbackLLM:
    """Simple fallback LLM when transformers fails"""
    def predict(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        if "booking" in prompt_lower or "appointment" in prompt_lower:
            return "booking"
        elif any(word in prompt_lower for word in ["hi", "hello", "hey", "greeting"]):
            return "Hello! How can I help you today?"
        else:
            return "I'm here to help! You can ask questions or book an appointment."
