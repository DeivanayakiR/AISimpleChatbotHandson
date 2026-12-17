# AI Simple Chatbot with Memory

## Project Overview

This is a hands-on Python project to build an AI-powered chatbot with conversation memory. The chatbot remembers previous interactions and uses conversation history to provide context-aware responses.

## Objectives

- Understand how to build an AI chatbot using Python.
- Integrate an LLM using an API.
- Implement conversation memory.
- Maintain conversational context across multiple interactions.
- Gain practical experience in AI application development.

## Features

- Interactive chatbot interface.
- AI-powered responses.
- Conversation memory.
- Context-aware conversations.
- Persistent storage of chat history using SQLite.
- Environment variable-based API key management.

## Conversation Memory / Database

The project uses an SQLite database named `banking_chat_history.db` to store chatbot conversation history.

This enables the chatbot to:

- Store previous conversations.
- Retrieve conversation history.
- Maintain context across interactions.
- Provide more relevant responses based on previous messages.

**Note:** The database file is excluded from GitHub if it contains actual conversation data. The application can create the database when required.

## Technologies Used

- Python
- SQLite
- Groq API (if used)
- Streamlit (if used)
- Large Language Models (LLMs)

## Project Structure

```text
AISimpleChatbotHandson/
│
├── app.py
├── banking_chat_history.db
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

*Note: Update this structure to match the actual files and folders in your project.*

## Prerequisites

- Python 3.10 or above
- Git
- Required API key

## Installation and Setup

### 1. Clone the repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project directory

```powershell
cd AISimpleChatbotHandson
```

### 3. Create a virtual environment

```powershell
python -m venv .venv
```

### 4. Activate the virtual environment

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```powershell
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root directory and add your API key.

```env
GROQ_API_KEY=your_groq_api_key
```

Never upload your actual `.env` file or API keys to GitHub.

### 7. Run the application

If the project uses Streamlit:

```powershell
streamlit run app.py
```

## Learning Outcomes

- Practical experience in Python-based AI application development.
- Understanding LLM integration with external APIs.
- Understanding chatbot conversation memory.
- Working with SQLite for persistent chat history.
- Managing API keys using environment variables.
- Hands-on experience building AI-powered applications.

## Project Purpose

This project is developed as part of hands-on learning to strengthen practical knowledge of AI chatbot development, LLM integration, and conversational memory.

## Author

Developed as a hands-on learning project.
