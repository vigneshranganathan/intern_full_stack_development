# VoltieAI Chatbot

A Django-based Electrical Machines Q&A platform that allows authenticated users to ask questions related to electrical machines and receive AI-generated answers using Groq (ChatGPT-compatible API).

## Features

* User Registration and Authentication
* Electrical Machines Question & Answer System
* Groq AI Integration
* MySQL Database Storage
* Question History Tracking
* Responsive User Interface
* Ubuntu Server Deployment

## Technology Stack

### Backend

* Django 5
* Python 3

### Database

* MySQL

### AI Integration

* Groq API
* Llama 3.1 8B Instant

### Frontend

* HTML
* CSS
* JavaScript
* AJAX

### Deployment

* Ubuntu Server (Azure VM)

---

## Database Schema

### QAEntry

| Field         | Type             |
| ------------- | ---------------- |
| user          | ForeignKey(User) |
| question_text | TextField        |
| answer_text   | TextField        |
| plugin_source | CharField        |
| created_at    | DateTimeField    |

---

## Installation

### Clone Repository

```bash
git clone <repository-url>
cd intern_full_stack_development
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

Linux/Ubuntu:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file:

```env
SECRET_KEY=your_secret_key

DB_NAME=electrical_qna_db
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306

GROQ_API_KEY=your_groq_api_key
```

---

## Database Setup

```bash
python manage.py migrate
```

Create admin user:

```bash
python manage.py createsuperuser
```

---

## Run Application

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000
```

---

## Ubuntu Deployment (Azure VM)

Application deployed on Ubuntu Server hosted on Microsoft Azure.

Public URL:

```text
http://172.201.217.101:8000
```

### Deployment Steps

```bash
sudo apt update

sudo apt install python3 python3-pip python3-venv mysql-server git -y

git clone <repository-url>

cd intern_full_stack_development

python3 -m venv venv

source venv/bin/activate

pip install -r requirements.txt

python manage.py migrate

python manage.py runserver 0.0.0.0:8000
```

---

## Testing

Verified:

* User Registration
* User Login
* Question Submission
* AI Answer Generation
* MySQL Persistence
* Responsive UI
* Ubuntu Deployment

---

## Sample Question

Question:

```text
What is a transformer?
```

The system generates an AI-powered answer and stores both the question and answer in MySQL.

---


