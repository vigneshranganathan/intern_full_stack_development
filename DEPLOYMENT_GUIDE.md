# Local Ubuntu Deployment Guide

This guide walks through deploying the **Electrical Machines Q&A
Platform** on a Local Ubuntu machine (Ubuntu 22.04/24.04) using a Python
virtual environment, MySQL, Gunicorn, and Nginx — after it has already
been developed and tested locally on Windows (Phase 1).

You can either follow the manual steps below, or run the provided
automation script `deploy/setup_ubuntu.sh` which performs the same steps.

---

## 0. Prerequisites

- A Local Ubuntu machine/VM with `sudo` access.
- The project files copied over (e.g. via `git clone`, `scp`, or a shared
  folder), OR available in the current directory if you're running this
  guide from the project root itself.
- A Google Gemini API key.

---

## 1. Install System Packages

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip \
    mysql-server libmysqlclient-dev pkg-config build-essential \
    nginx git
```

- `python3-venv` / `python3-pip` — Python tooling
- `mysql-server` — MySQL database
- `libmysqlclient-dev`, `pkg-config`, `build-essential` — required to
  compile the `mysqlclient` Python package
- `nginx` — reverse proxy / web server
- `git` — optional, if pulling the project from a repository

Verify MySQL is running:
```bash
sudo systemctl status mysql
```

---

## 2. Configure MySQL

Secure the installation (optional but recommended):
```bash
sudo mysql_secure_installation
```

Create the database and application user:
```bash
sudo mysql -u root -p < deploy/mysql_setup.sql
```
Or manually:
```sql
CREATE DATABASE electrical_qa_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'electrical_qa_user'@'localhost' IDENTIFIED BY 'change-this-password';
GRANT ALL PRIVILEGES ON electrical_qa_db.* TO 'electrical_qa_user'@'localhost';
FLUSH PRIVILEGES;
```

> Use the same username/password in your `.env` file (`DB_USER`,
> `DB_PASSWORD`).

---

## 3. Place the Project and Create a Virtual Environment

A common convention is `/opt/electrical_qa_platform`:

```bash
sudo mkdir -p /opt/electrical_qa_platform
sudo chown "$USER":"$USER" /opt/electrical_qa_platform
rsync -a --exclude 'venv' --exclude '__pycache__' --exclude 'db.sqlite3' \
    ./ /opt/electrical_qa_platform/
cd /opt/electrical_qa_platform
mkdir -p logs
```

Create and activate the virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 4. Configure Environment Variables

```bash
cp .env.example .env
nano .env
```

Set at minimum:
```dotenv
DJANGO_SECRET_KEY=<generate-a-long-random-string>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_CSRF_TRUSTED_ORIGINS=http://127.0.0.1,http://localhost

DB_ENGINE=mysql
DB_NAME=electrical_qa_db
DB_USER=electrical_qa_user
DB_PASSWORD=change-this-password
DB_HOST=127.0.0.1
DB_PORT=3306

GEMINI_API_KEY=<your-real-gemini-api-key>
GEMINI_MODEL_NAME=gemini-2.0-flash
```

Generate a secret key quickly:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

---

## 5. Apply Migrations, Collect Static Files, Create Superuser

```bash
source venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

---

## 6. Sanity-Check with the Dev Server (optional)

Before wiring up Gunicorn/Nginx, confirm the app runs standalone:
```bash
python manage.py runserver 0.0.0.0:8000
```
Visit `http://127.0.0.1:8000/` from the Ubuntu machine (or
`http://<ubuntu-ip>:8000/` from another device on the same network).
Stop with `Ctrl+C` once confirmed, then continue.

---

## 7. Configure Gunicorn

Test Gunicorn manually first:
```bash
gunicorn --bind 127.0.0.1:8000 config.wsgi:application
```
If that serves the app correctly, install it as a systemd service so it
starts automatically and restarts on failure.

```bash
sudo cp deploy/gunicorn.service /etc/systemd/system/electrical_qa.service
```

> Open `/etc/systemd/system/electrical_qa.service` and confirm
> `WorkingDirectory`, `EnvironmentFile`, and the socket path match your
> actual project location (`/opt/electrical_qa_platform` by default).

```bash
sudo systemctl daemon-reload
sudo systemctl enable electrical_qa
sudo systemctl start electrical_qa
sudo systemctl status electrical_qa
```

Check logs if something fails:
```bash
journalctl -u electrical_qa -f
tail -f /opt/electrical_qa_platform/logs/gunicorn-error.log
```

---

## 8. Configure Nginx

```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/electrical_qa
sudo ln -sf /etc/nginx/sites-available/electrical_qa /etc/nginx/sites-enabled/electrical_qa
sudo rm -f /etc/nginx/sites-enabled/default   # optional, avoids the default site conflicting
sudo nginx -t
sudo systemctl restart nginx
```

`deploy/nginx.conf` proxies requests to Gunicorn over a Unix socket and
serves `/static/` and `/media/` directly from disk for performance.

---

## 9. Firewall (if UFW is enabled)

```bash
sudo ufw allow 'Nginx Full'
```

---

## 10. Verify the Deployment

From a browser (or `curl`) on the Ubuntu machine or another device on
the same network:

```bash
curl -I http://127.0.0.1/
```

Then manually verify in a browser:
- **Home page** loads with styling (confirms Nginx is serving static
  files correctly).
- **Register** a new account.
- **Login** with that account.
- **Ask a Question** — confirm Gemini responds (this validates the
  `.env` `GEMINI_API_KEY` and outbound internet access from the Ubuntu
  machine).
- Ask the **same** question again — confirm the "Reused" badge appears
  and no duplicate Gemini call happens.
- Check **Question History** and **Admin** (`/admin/`) to confirm data
  is persisted in MySQL (`mysql -u electrical_qa_user -p electrical_qa_db
  -e "SELECT COUNT(*) FROM qa_question;"`).
- **Logout** and confirm `Ask a Question` redirects to login when
  unauthenticated.

---

## 11. Common Issues & Fixes

| Symptom | Likely Cause | Fix |
|---|---|---|
| 502 Bad Gateway | Gunicorn not running / socket path mismatch | `systemctl status electrical_qa`, check socket path in `nginx.conf` matches `gunicorn.service` |
| Static files missing (unstyled page) | `collectstatic` not run, or wrong `STATIC_ROOT` path in `nginx.conf` | Re-run `python manage.py collectstatic --noinput`; confirm `alias` path in nginx config |
| `django.db.utils.OperationalError` | MySQL not running or wrong credentials in `.env` | `systemctl status mysql`; verify `DB_USER`/`DB_PASSWORD` |
| Gemini errors ("GEMINI_API_KEY is not configured") | `.env` missing/blank key, or `EnvironmentFile` path wrong in the systemd unit | Confirm `.env` has a real key and the systemd unit points to the correct `.env` path |
| `Invalid HTTP_HOST header` | Domain/IP not in `DJANGO_ALLOWED_HOSTS` | Add it to `.env` and restart `electrical_qa` service |
| CSS/JS 403/404 via Nginx | `STATIC_ROOT` / `alias` path mismatch or permissions | Ensure `/opt/electrical_qa_platform/staticfiles` exists and is world-readable |

---

## 12. Updating the Deployed App

```bash
cd /opt/electrical_qa_platform
source venv/bin/activate
git pull            # or re-sync updated files
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
deactivate
sudo systemctl restart electrical_qa
sudo systemctl restart nginx
```
