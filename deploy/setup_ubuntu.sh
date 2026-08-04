#!/usr/bin/env bash
# ==========================================================================
# Local Ubuntu deployment helper for Electrical Machines Q&A Platform
# Run from the project root: bash deploy/setup_ubuntu.sh
# Review each step before running on a real machine — this script installs
# system packages and needs sudo privileges.
# ==========================================================================
set -euo pipefail

PROJECT_DIR="/opt/electrical_qa_platform"

echo ">> Installing system packages (Python, MySQL, Nginx, build tools)..."
sudo apt update
sudo apt install -y python3 python3-venv python3-pip \
    mysql-server libmysqlclient-dev pkg-config build-essential \
    nginx git

echo ">> Creating project directory at ${PROJECT_DIR} (if not present)..."
sudo mkdir -p "${PROJECT_DIR}"
sudo chown "$USER":"$USER" "${PROJECT_DIR}"

echo ">> Copying project files..."
rsync -a --exclude 'venv' --exclude '__pycache__' --exclude 'db.sqlite3' ./ "${PROJECT_DIR}/"

cd "${PROJECT_DIR}"
mkdir -p logs

echo ">> Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo ">> Configure your .env file now (copy from .env.example) before continuing:"
echo "   cp .env.example .env && nano .env"
read -p "Press Enter once .env is configured to continue..."

echo ">> Applying database migrations..."
python manage.py migrate

echo ">> Collecting static files..."
python manage.py collectstatic --noinput

echo ">> Creating Django superuser (for /admin access)..."
python manage.py createsuperuser || true

deactivate

echo ">> Installing Gunicorn systemd service..."
sudo cp deploy/gunicorn.service /etc/systemd/system/electrical_qa.service
sudo systemctl daemon-reload
sudo systemctl enable electrical_qa
sudo systemctl restart electrical_qa

echo ">> Installing Nginx site..."
sudo cp deploy/nginx.conf /etc/nginx/sites-available/electrical_qa
sudo ln -sf /etc/nginx/sites-available/electrical_qa /etc/nginx/sites-enabled/electrical_qa
sudo nginx -t
sudo systemctl restart nginx

echo ">> Done. Visit http://127.0.0.1/ (or your server's IP) to view the app."
