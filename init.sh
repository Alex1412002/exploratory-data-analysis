#!/usr/bin/env bash
set -e

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
else
  echo ".env introuvable, j'arrête."
  exit 1
fi

echo "➡️  Lancement du docker compose..."
docker compose up -d --build

