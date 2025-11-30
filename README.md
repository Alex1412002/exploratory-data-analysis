# Projet EDA – SCIA-G Exercice de Fouille interactive de motifs avec préférences de l’utilisateur

## Requirements

### Deploiement en production

- docker compose

### Developpement

- python 3.1x
- node 22+
- docker compose



## Production deploiement

Fixer les variables d'environnement dans un `.env` a la racine
```
POSTGRES_USER=eda
POSTGRES_PASSWORD=eda2026
POSTGRES_DB=eda_db
DATABASE_URL="postgresql://eda:eda2026@postgres:5432/eda_db?schema=public"

MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=supersecretpassword
MINIO_BUCKET=eda

S3_ENDPOINT=http://minio:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=supersecretpassword
S3_BUCKET=eda
S3_REGION=us-east-1

AUTH_SECRET=lalalala
FAST_API_URL=http://backend:8001
```

```sh
docker compose up -d --build
```

## Developpement deploiement

Fixer les variables d'environnement dans un `.env` a la racine
```
POSTGRES_USER=...
POSTGRES_PASSWORD=...
POSTGRES_DB=...
DATABASE_URL="postgresql://<POSTGRES_USER>:<POSTGRES_PASSWORD>@localhost:5432/<POSTGRES_DB>?schema=public"

MINIO_ROOT_USER=...
MINIO_ROOT_PASSWORD=...
MINIO_BUCKET=...

S3_ENDPOINT=http://localhost:9000
S3_ACCESS_KEY=...
S3_SECRET_KEY=...
S3_BUCKET=eda
S3_REGION=us-east-1

AUTH_SECRET=...
FAST_API_URL=http://localhost:8001
```

```sh
docker compose -f docker-compose.local.yml up -d --build
```

Dans un premier terminal
```sh
uvicorn backend.src.api.main:app --host 0.0.0.0 --port 8001 --reload
```

Dans un second terminal
```
cd nextjs
npm run dev
```



