#!/usr/bin/env bash
set -euo pipefail

APP_DIR=/opt/codesage-ai

sudo dnf update -y
sudo dnf install -y docker git
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker ec2-user

sudo mkdir -p "${APP_DIR}"
sudo chown ec2-user:ec2-user "${APP_DIR}"

if [ ! -d "${APP_DIR}/.git" ]; then
  git clone "$1" "${APP_DIR}"
else
  cd "${APP_DIR}"
  git pull
fi

cd "${APP_DIR}"
docker compose -f docker-compose.ec2.yml up -d --build
