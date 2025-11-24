#!/usr/bin/env bash
set -e

# Charger les variables du .env
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
else
  echo ".env introuvable"
  exit 1
fi

echo "➡️  Lancement du docker compose..."
docker compose -f docker-compose.local.yml up -d --build

pip install -r requirements.txt
cd nextjs
npm install
npx prisma generate
npx prisma db push
