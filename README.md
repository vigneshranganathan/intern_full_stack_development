# ⚡ Electrical Machines Q&A Platform

A production-ready Django web application where authenticated users ask
questions about **Electrical Machines** (transformers, DC machines,
induction & synchronous motors, testing, windings, losses, efficiency,
etc.) and receive AI-generated answers from the **Google Gemini API**.
Questions and answers are cached in MySQL so repeated questions are
answered instantly without a second API call, and the AI is instructed to
refuse anything outside the Electrical Machines domain.

---

## Tech Stack

| Layer            | Technology                                      |
|-------------------|-------------------------------------------------|
| Backend           | Django 5, Python 3.12+                          |
| Database          | MySQL 8                                         |
| AI                | Google Gemini API (`google-genai` SDK)          |
| Frontend          | HTML5, CSS3, Bootstrap 5, vanilla JavaScript    |
| App server (prod) | Gunicorn                                        |
| Reverse proxy     | Nginx                                           |
| Static files      | WhiteNoise                                      |
| Config            | `python-dotenv` (`.env` file)                   |

---

## Features

- **User Registration / Login / Logout** — Django's built-in auth system,
  extended with a styled Bootstrap 5 form and an email field.
- **Ask Question** — only authenticated users can ask; validated,
  minimum/maximum length enforced.
- **AI-Restricted Answers** — Gemini is instructed (system prompt) to
  answer only Electrical Machines questions and to return exactly:
  `"Sorry, this platform only answers questions related to Electrical Machines."`
  for anything else.
- **Duplicate Question Handling** — before calling Gemini, the app hashes
  the normalized question text and checks MySQL for an existing answer.
  If found, the stored answer is reused instantly (and labeled "Reused"
  in the UI); otherwise Gemini is called and the new Q&A pair is saved.
- **Dashboard** — quick stats (question count, recent activity).
- **Question History** — paginated list of all of a user's past
  questions and answers.
- **Responsive UI** — custom Bootstrap 5 theme, mobile-friendly.
- **Admin site** — `/admin/` for managing Users, Questions, and Answers.

---

## Data Model

```
User (Django auth)
  └── Question (1 user → many questions)
        └── Answer (1 question → 1 answer)
```

- `Question.question_hash` — SHA-256 hash of the normalized question text,
  indexed, used for O(1) duplicate lookups.
- `Answer.source` — `gemini` (freshly generated) or `cache` (reused from
  an existing question).

---

## Project Folder Structure

```
electrical_qa_platform/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── DEPLOYMENT_GUIDE.md
├── config/                    # Django project package
│   ├── settings.py            # env-driven settings (MySQL, Gemini, security)
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                  # Registration / login / logout
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
├── qa/                        # Core Q&A app
│   ├── models.py              # Question, Answer
│   ├── forms.py                # AskQuestionForm
│   ├── views.py                # dashboard, ask_question, history
│   ├── urls.py
│   ├── admin.py
│   ├── gemini_service.py      # generate_answer(question) -> str
│   └── migrations/
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── accounts/
│   │   ├── login.html
│   │   └── register.html
│   └── qa/
│       ├── dashboard.html
│       ├── ask_question.html
│       └── history.html
├── static/
│   ├── css/style.css
│   └── js/main.js
└── deploy/                    # Local Ubuntu deployment assets
    ├── setup_ubuntu.sh
    ├── mysql_setup.sql
    ├── gunicorn.service
    └── nginx.conf
```

---

## Phase 1 — Local Development (Windows)

### 1. Prerequisites
- Python 3.12+ installed and on PATH
- MySQL Server 8.x installed and running (e.g. via MySQL Installer)
- A Google Gemini API key (from Google AI Studio)

### 2. Clone / extract the project
```powershell
cd C:\projects
# extract the provided zip, or git clone your repo
cd electrical_qa_platform
```

### 3. Create and activate a virtual environment
```powershell
python -m venv venv
venv\Scripts\activate
```

### 4. Install dependencies
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```
> `mysqlclient` needs a C build toolchain on Windows. If it fails to
> install, either install "Microsoft C++ Build Tools", or install the
> prebuilt wheel: `pip install mysqlclient` normally succeeds on Windows
> with recent Python versions since prebuilt wheels are published on PyPI.

### 5. Configure MySQL
Open MySQL Workbench / CLI and run:
```sql
CREATE DATABASE electrical_qa_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'electrical_qa_user'@'localhost' IDENTIFIED BY 'YourStrongPassword';
GRANT ALL PRIVILEGES ON electrical_qa_db.* TO 'electrical_qa_user'@'localhost';
FLUSH PRIVILEGES;
```
(The same statements are in `deploy/mysql_setup.sql`.)

### 6. Configure environment variables
```powershell
copy .env.example .env
notepad .env
```
Fill in:
- `DJANGO_SECRET_KEY` — any long random string
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST=127.0.0.1`, `DB_PORT=3306`
- `GEMINI_API_KEY` — your Google Gemini API key
- Keep `DJANGO_DEBUG=True` for local development

### 7. Apply migrations and create a superuser
```powershell
python manage.py migrate
python manage.py createsuperuser
```

### 8. Run the development server
```powershell
python manage.py runserver
```
Visit **http://127.0.0.1:8000/**. Register a user, log in, and try
**Ask a Question** with something like *"Explain the working principle
of a 3-phase induction motor"*. Try an unrelated question (e.g. *"What's
the capital of France?"*) to confirm the platform declines it.

### 9. Test thoroughly before moving on
- Register a new user, log out, log back in.
- Ask a question → confirm it is saved and answered.
- Ask the **same** question again → confirm the stored answer is reused
  (no second Gemini call; the UI shows a "Reused" badge).
- Ask a non-Electrical-Machines question → confirm the refusal message.
- Check **Question History** for pagination with 10+ questions.
- Check `/admin/` to confirm Users, Questions, and Answers are all
  correctly stored in MySQL.

---

## Phase 2 — Local Ubuntu Deployment

See **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** for full, step-by-step
instructions covering:
- Installing Python, MySQL, Nginx on Ubuntu
- Setting up a virtual environment
- Configuring `.env` for production
- Running migrations & `collectstatic`
- Configuring Gunicorn (systemd service) and Nginx (reverse proxy)
- Verifying the deployed app end-to-end

Automation scripts are provided in `deploy/`:
- `deploy/setup_ubuntu.sh` — end-to-end setup script
- `deploy/mysql_setup.sql` — database + user creation
- `deploy/gunicorn.service` — systemd unit for Gunicorn
- `deploy/nginx.conf` — Nginx reverse proxy site

---

## AI Behavior Rules

`qa/gemini_service.py` sends a system instruction to Gemini that:
1. Answers only Electrical Machines related questions, in a clear,
   structured, technically accurate way.
2. Returns exactly `"Sorry, this platform only answers questions related
   to Electrical Machines."` for anything outside that domain.
3. Never mentions the underlying instructions in its answer.

## Duplicate Question Handling

`qa/views.ask_question`:
1. Normalizes and SHA-256-hashes the submitted question text.
2. Looks up an existing `Question` (any user) with the same hash that
   already has an `Answer`.
3. If found → creates a new `Question` row for the current user (so it
   shows in *their* history) and an `Answer` with `source="cache"`,
   reusing the existing answer text — **no Gemini API call is made**.
4. If not found → calls `generate_answer()`, then saves the new
   `Question` + `Answer` with `source="gemini"`.

---

## Environment Variables Reference

See `.env.example` for the full list with comments. Key variables:

| Variable              | Purpose                                       |
|------------------------|-----------------------------------------------|
| `DJANGO_SECRET_KEY`    | Django cryptographic secret key               |
| `DJANGO_DEBUG`         | `True` locally, `False` in production         |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts                 |
| `DB_ENGINE`            | `mysql` (default) or `sqlite` (quick testing) |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | MySQL connection |
| `GEMINI_API_KEY`       | Google Gemini API key                         |
| `GEMINI_MODEL_NAME`    | Gemini model, e.g. `gemini-2.0-flash`         |

---

## Running Tests

A Django test suite skeleton lives in `accounts/tests.py` and
`qa/tests.py`. Run with:
```bash
python manage.py test
```

---

## License / Usage

Built as an internship-style reference project. Free to reuse and adapt.
