# Spécification des Endpoints de l'API

## Base URL
`http://localhost:8000`

---

## Endpoints disponibles

### 1. Root - Point d'entrée
**GET** `/`

#### Description
Point d'entrée principal de l'API qui retourne les informations de base.

#### Requête
- **Méthode**: GET
- **Paramètres**: Aucun
- **Body**: Aucun

#### Réponse
- **Status**: 200 OK
- **Content-Type**: application/json

```json
{
    "message": "EDA Mining API",
    "version": "1.0.0",
    "status": "running"
}
```

---

### 2. Health Check - Vérification d'état
**GET** `/health`

#### Description
Endpoint de vérification de l'état du backend. Permet de confirmer que le service est opérationnel.

#### Requête
- **Méthode**: GET
- **Paramètres**: Aucun
- **Body**: Aucun

#### Réponse
- **Status**: 200 OK
- **Content-Type**: application/json

```json
{
    "status": "healthy",
    "timestamp": "2025-11-10T14:30:00.123456",
    "service": "EDA Mining API"
}
```

#### Champs de la réponse
| Champ | Type | Description |
|-------|------|-------------|
| status | string | État du service ("healthy") |
| timestamp | string | Horodatage au format ISO 8601 |
| service | string | Nom du service |
