# 🚀 AI-Powered HCP CRM (LangGraph Agent)

An autonomous, Human-in-the-Loop Customer Relationship Management (CRM) system built for Life Sciences Field Representatives. This application utilizes a LangGraph agent to handle complex, multi-step dictations and manage PostgreSQL database records using natural language.

## ✨ Features & Agent Tools

The system is powered by a ReAct agent equipped with **5 distinct tools** to handle the entire lifecycle of a rep's interaction:

1. **Form Drafter (`log_interaction`)**: Extracts entities (HCP name, topics, sentiment) from dictation to instantly draft UI forms.
2. **Database Modifier (`edit_interaction`)**: Searches and surgically updates past meeting records in the database.
3. **Context Engine (`fetch_hcp_history`)**: Retrieves and summarizes past meeting notes so the rep can prep before a drop-in visit.
4. **Action Scheduler (`schedule_follow_up`)**: Dynamically calculates dates (e.g., "next Tuesday") and logs follow-up tasks.
5. **Knowledge Base (`search_sales_materials`)**: Retrieves specific sales collateral (e.g., Trial PDFs) requested by the user.

## 🏗️ Architecture

- **Frontend:** React.js / Tailwind CSS
- **Backend:** FastAPI / Python
- **AI/Agent:** LangGraph / LangChain
- **Database:** PostgreSQL
- **Infrastructure:** Docker & Docker Compose (with Hot-Reload Volumes)

## 🚀 Getting Started

### Prerequisites
Make sure you have **Docker** and **Docker Compose** installed on your machine.

### Installation & Run
1. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd <your-repo-name>
Boot the application using Docker Compose:

Bash
docker-compose up --build -d
Access the application:

Frontend UI: http://localhost:3000

Backend API (Swagger): http://localhost:8000/docs

### 🗄️ Viewing the Database
To view the PostgreSQL database live in VS Code:

Install the Database Client extension.

Create a new PostgreSQL connection with these credentials:

Host: 127.0.0.1

Port: 5444 (Mapped externally to bypass local host conflicts)

Username: myuser

Password: mypassword

Database: hcp_crm_db

### 💡 How to Test (Human-in-the-Loop)
Type a natural language prompt in the UI (e.g., "Draft a meeting with Dr. Sarah Connor for today. She had a positive sentiment.")

The AI will process the text and auto-fill the form on the left.

Review the drafted data. If corrections are needed, tell the AI (e.g., "Change her sentiment to negative").

Once verified, manually click Save Interaction to commit the record to the database.