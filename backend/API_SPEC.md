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

---

## Preprocessing Pipeline

Le preprocessing est divisé en 4 étapes séquentielles :

### 3. Étape 1 : Load - Chargement des données
**POST** `/preprocessing/load`

#### Description
Charge un fichier depuis MinIO S3 et retourne un aperçu des données brutes.

#### Requête
- **Méthode**: POST
- **Content-Type**: application/json

#### Body
```json
{
    "bucket_name": "datasets",
    "file_path": "data/transactions.csv",
    "data_type": "transactional",
    "format_type": "auto"
}
```

#### Paramètres du body
| Champ | Type | Obligatoire | Description |
|-------|------|-------------|-------------|
| bucket_name | string | Oui | Nom du bucket MinIO |
| file_path | string | Oui | Chemin du fichier dans le bucket |
| data_type | string | Non | Type: "transactional" ou "sequential" (défaut: "transactional") |
| format_type | string | Non | Format: "csv", "transaction", "basket", "auto" (défaut: "auto") |

#### Réponse
```json
{
    "success": true,
    "message": "Données chargées avec succès",
    "loaded_file_path": "loaded/transactions_loaded.json",
    "data_preview": [
        {"transaction_id": 0, "item": "bread"},
        {"transaction_id": 0, "item": "milk"}
    ],
    "columns": ["transaction_id", "item"],
    "row_count": 1000
}
```

---

### 4. Étape 2 : Clean - Nettoyage des données
**POST** `/preprocessing/clean`

#### Description
Nettoie les données : suppression des valeurs manquantes, normalisation des noms, tri par timestamp, suppression des doublons.

#### Requête
- **Méthode**: POST
- **Content-Type**: application/json

#### Body
```json
{
    "bucket_name": "datasets",
    "file_path": "loaded/transactions_loaded.json",
    "data_type": "transactional",
    "remove_missing": true,
    "normalize_names": true,
    "remove_duplicates": true
}
```

#### Paramètres du body
| Champ | Type | Obligatoire | Description |
|-------|------|-------------|-------------|
| bucket_name | string | Oui | Nom du bucket MinIO |
| file_path | string | Oui | Chemin du fichier chargé |
| data_type | string | Oui | Type: "transactional" ou "sequential" |
| remove_missing | boolean | Non | Supprimer les valeurs manquantes (défaut: true) |
| normalize_names | boolean | Non | Normaliser les noms (minuscules, trim) (défaut: true) |
| remove_duplicates | boolean | Non | Supprimer doublons consécutifs pour séquentiel (défaut: true) |

#### Réponse
```json
{
    "success": true,
    "message": "Données nettoyées avec succès",
    "cleaned_file_path": "cleaned/transactions_cleaned.json",
    "statistics": {
        "row_count": 950,
        "columns": ["transaction_id", "item"],
        "missing_values_removed": true,
        "normalized": true
    },
    "sample_data": [...]
}
```

---

### 5. Étape 3 : Aggregate - Agrégation des données
**POST** `/preprocessing/aggregate`

#### Description
Agrège les données par transaction/utilisateur selon les colonnes spécifiées.

**Transactionnel** : regroupe par ClientID et Date pour créer des ensembles d'items.
**Séquentiel** : regroupe par UserID et trie par timestamp pour créer des séquences ordonnées.

#### Requête
- **Méthode**: POST
- **Content-Type**: application/json

#### Body - Exemple Transactionnel
```json
{
    "bucket_name": "datasets",
    "file_path": "cleaned/transactions_cleaned.json",
    "data_type": "transactional",
    "group_by_columns": ["transaction_id"],
    "item_column": "item",
    "timestamp_column": null
}
```

#### Body - Exemple Séquentiel
```json
{
    "bucket_name": "datasets",
    "file_path": "cleaned/sequences_cleaned.json",
    "data_type": "sequential",
    "group_by_columns": ["user_id"],
    "item_column": "page",
    "timestamp_column": "timestamp"
}
```

#### Paramètres du body
| Champ | Type | Obligatoire | Description |
|-------|------|-------------|-------------|
| bucket_name | string | Oui | Nom du bucket MinIO |
| file_path | string | Oui | Chemin du fichier nettoyé |
| data_type | string | Oui | Type: "transactional" ou "sequential" |
| group_by_columns | array[string] | Oui | Colonnes pour grouper (ex: ["ClientID", "Date"]) |
| item_column | string | Oui | Colonne contenant les items/events |
| timestamp_column | string | Non | Colonne timestamp (pour séquentiel) |

#### Réponse
```json
{
    "success": true,
    "message": "Données agrégées avec succès",
    "aggregated_file_path": "aggregated/transactions_aggregated.json",
    "statistics": {
        "data_type": "transactional",
        "number_transactions": 100,
        "number_unique_items": 25,
        "avg_length": 4.5,
        "min_length": 2,
        "max_length": 8
    },
    "sample_transactions": [
        ["bread", "milk", "butter"],
        ["apple", "banana"],
        ["bread", "cheese", "wine"]
    ]
}
```

---

### 6. Étape 4 : Transform - Transformation des données
**POST** `/preprocessing/transform`

#### Description
Transforme les données finales : filtre par longueur minimale, segmente les séquences trop longues.

#### Requête
- **Méthode**: POST
- **Content-Type**: application/json

#### Body
```json
{
    "bucket_name": "datasets",
    "file_path": "aggregated/transactions_aggregated.json",
    "data_type": "transactional",
    "binarize": false,
    "numerical_columns": null,
    "max_sequence_length": 50,
    "min_length": 2
}
```

#### Paramètres du body
| Champ | Type | Obligatoire | Description |
|-------|------|-------------|-------------|
| bucket_name | string | Oui | Nom du bucket MinIO |
| file_path | string | Oui | Chemin du fichier agrégé |
| data_type | string | Oui | Type: "transactional" ou "sequential" |
| binarize | boolean | Non | Binariser colonnes numériques (défaut: false) |
| numerical_columns | array[string] | Non | Colonnes à binariser |
| max_sequence_length | integer | Non | Longueur max des séquences (segmentation) |
| min_length | integer | Non | Longueur minimale (défaut: 1) |

#### Réponse
```json
{
    "success": true,
    "message": "Données transformées avec succès",
    "transformed_file_path": "preprocessed/transactions_preprocessed.json",
    "statistics": {
        "data_type": "transactional",
        "number_transactions": 95,
        "number_unique_items": 25,
        "avg_length": 4.8,
        "min_length": 2,
        "max_length": 8,
        "total_items": 456
    },
    "sample_transactions": [
        ["bread", "milk", "butter"],
        ["apple", "banana"]
    ]
}
```

---

## Erreurs communes

Tous les endpoints peuvent retourner :
- **400**: Paramètres invalides ou colonnes manquantes
- **404**: Fichier introuvable dans le bucket
- **500**: Erreur interne lors du traitement
