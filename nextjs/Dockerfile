# Étape 1 : Build
FROM node:latest AS builder

WORKDIR /app

# Copier les fichiers de dépendances
COPY package*.json ./

# Installation des dépendances (mode reproductible)
RUN npm install

# Copier le reste du code
COPY . .

# Build de l’application Next.js
RUN npx prisma generate

RUN npm run build

# Supprimer les dépendances de développement
RUN npm prune --omit=dev


# Étape 2 : Exécution (runtime)
FROM node:latest AS runner

WORKDIR /app

ENV NODE_ENV=production
ENV PORT=3000

# Copier uniquement ce qui est nécessaire pour le run
COPY --from=builder /app/package*.json ./
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/prisma ./prisma
RUN npx prisma generate
RUN if [ -f /app/next.config.js ]; then cp /app/next.config.js ./next.config.js; fi

# Créer un utilisateur non-root pour la sécurité
RUN useradd -m nextjsuser
USER nextjsuser

EXPOSE 3000

CMD ["npm", "run", "start"]
