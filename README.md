# 🏥 AI Doctor Appointment Booking Assistant

An intelligent chat-based Streamlit application that helps users book doctor appointments through natural conversation, powered by RAG (Retrieval-Augmented Generation) for answering questions from uploaded PDF documents.

## ✨ Features

- **💬 Chat Interface**: Natural conversation with AI assistant
- **📄 RAG Support**: Upload PDFs and ask questions based on document content
- **📅 Smart Booking**: Multi-turn conversation to collect booking details
- **✅ Confirmation Flow**: Review and confirm before saving
- **💾 SQLite Database**: Persistent storage of customers and bookings
- **📊 Admin Dashboard**: View and filter all bookings
- **📧 Email Notifications**: Mock email service for booking confirmations

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **AI/LLM**: LangChain with OpenAI (Emergent LLM Key compatible)
- **RAG**: FAISS vector store with OpenAI embeddings
- **Database**: SQLite
- **PDF Processing**: PyPDF via LangChain

## 📁 Project Structure

```
project_root/
│
├─ app/
│   ├─ main.py                 # Streamlit entry point
│   ├─ chat_logic.py           # Intent detection + memory
│   ├─ booking_flow.py         # Slot filling & confirmation
│   ├─ rag_pipeline.py         # PDF ingestion + RAG
│   ├─ tools.py                # RAG / DB / Email tools
│   ├─ admin_dashboard.py      # Admin UI
│   └─ config.py               # Constants & settings
│
├─ db/
│   ├─ database.py             # SQLite connection
│   └─ models.py               # Table schemas
│
├─ requirements.txt
├─ README.md
└─ .streamlit/
    └─ secrets.toml
```

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-booking
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API keys**
   
   Create `.streamlit/secrets.toml` file:
   ```toml
   OPENAI_API_KEY = "your-openai-api-key-here"
   ```

4. **Run the application**
   ```bash
   streamlit run main.py
   ```
   
   Or alternatively:
   ```bash
   streamlit run app/main.py
   ```

## 📖 Usage

### For Users

1. **Upload PDFs** (optional): Upload medical documents or clinic information PDFs in the sidebar, then click "Process PDFs"
2. **Ask Questions**: Type questions about services, doctors, or clinic information
3. **Book Appointment**: Say "I want to book an appointment" or similar phrases like:
   - "Book an appointment"
   - "Schedule a consultation"
   - "I need to see a doctor"
4. **Provide Details**: Answer questions one by one:
   - Patient Name
   - Email Address (validated format)
   - Phone Number (at least 10 digits)
   - Doctor/Service Type (e.g., "General Physician", "Cardiologist")
   - Preferred Date (YYYY-MM-DD format, e.g., 2024-12-25)
   - Preferred Time (HH:MM format, e.g., 14:30)
5. **Confirm**: Review details and confirm your booking with "Yes"

### For Admins

1. Navigate to **Admin Dashboard** from the sidebar
2. View all bookings in a table format
3. Filter by name, email, or date
4. View statistics and metrics

## 🔧 Configuration

Edit `app/config.py` to customize:

- LLM model and temperature
- Chunk size and overlap for RAG
- Maximum conversation history
- Booking intent keywords
- Database path

## 📊 Database Schema

### Customers Table
- `customer_id` (Primary Key)
- `name`
- `email` (Unique)
- `phone`
- `created_at`

### Bookings Table
- `id` (Primary Key)
- `customer_id` (Foreign Key)
- `booking_type`
- `date`
- `time`
- `status`
- `created_at`

## 🌐 Deployment on Streamlit Cloud

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Connect your GitHub repository
   - Set the main file path: `main.py` (or `app/main.py`)
   - Add secrets in the Streamlit Cloud dashboard:
     - `OPENAI_API_KEY`: Your OpenAI API key
   - Click "Deploy"

## 🎯 Key Features Explained

### Intent Detection
The system automatically detects if a user wants to book an appointment or ask a general question using keyword matching and LLM-based classification.

### Multi-turn Booking Flow
The booking flow collects required information one field at a time, validating inputs and asking for corrections when needed.

### RAG Pipeline
- PDFs are loaded and split into chunks
- Chunks are embedded using OpenAI embeddings
- FAISS vector store enables fast similarity search
- Relevant chunks are retrieved and used to generate answers

### Confirmation Logic
Before saving, users must confirm their booking details. This prevents accidental bookings and ensures data accuracy.

## 🐛 Error Handling

The application handles:
- Invalid email/date/time formats
- Missing booking details
- PDF upload errors
- Database connection failures
- API errors

All errors are displayed with friendly messages to guide users.

## 📝 Future Improvements

- Real email integration (SMTP/SendGrid)
- Calendar integration for available slots
- Multi-language support
- Voice input/output
- Appointment reminders
- Doctor availability checking
- Patient portal for viewing bookings

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues or questions, please open an issue on GitHub.

---

Built with ❤️ using Streamlit and LangChain
