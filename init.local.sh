#!/usr/bin/env bash
set -e

# Charger les variables du .env
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
else
  echo ".env introuvable, j'arrête."
  exit 1
fi

echo "➡️  Lancement du docker compose..."
docker compose -f docker-compose.local.yml up -d --build

echo "⏳ Attente que MinIO soit démarré..."

# Essaye d’identifier le réseau backend
NETWORK_NAME=$(docker network ls --format '{{.Name}}' | grep backend | head -n 1)
if [ -z "$NETWORK_NAME" ]; then
  echo "❌ Réseau backend introuvable."
  exit 1
fi

ATTEMPTS=0
until docker run --rm --network "$NETWORK_NAME" curlimages/curl:latest -s http://minio:9000/minio/health/live > /dev/null; do
  ATTEMPTS=$((ATTEMPTS+1))
  if [ "$ATTEMPTS" -ge 30 ]; then
    echo "❌ MinIO ne répond pas après plusieurs essais."
    exit 1
  fi
  echo "   ⏳ MinIO pas encore prêt, nouvelle tentative..."
  sleep 2
done
echo "✅ MinIO est prêt."

echo "🪣 Création du bucket $MINIO_BUCKET dans MinIO ..."

docker run --rm \
  --network "$NETWORK_NAME" \
  -v mc-config:/root/.mc \
  alpine:3.20 \
  sh -c "
    set -e
    apk add --no-cache curl >/dev/null
    curl -s https://dl.min.io/client/mc/release/linux-amd64/mc -o /usr/local/bin/mc
    chmod +x /usr/local/bin/mc
    mc alias set local http://minio:9000 \"$MINIO_ROOT_USER\" \"$MINIO_ROOT_PASSWORD\"
    mc mb -p \"local/$MINIO_BUCKET\" || echo 'bucket déjà présent'
  "

pip install -r requirements.txt
cd nextjs
npm install
npx prisma generate
npx prisma db push
