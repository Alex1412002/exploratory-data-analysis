from fastapi import APIRouter, HTTPException
from ..storage.minio_client import MinioClient
from ..preprocessing.loader import DataLoader
from ..preprocessing.transformer import DataTransformer
from .models import (
    LoadRequest,
    LoadResponse,
    CleanRequest,
    CleanResponse,
    AggregateRequest,
    AggregateResponse,
    TransformRequest,
    TransformResponse,
    PreprocessRequest,
    PreprocessResponse,
)
import json
import pandas as pd
from io import BytesIO
from pathlib import Path

router = APIRouter(prefix="/preprocessing", tags=["preprocessing"])


@router.post("/load", response_model=LoadResponse)
async def load_data(request: LoadRequest):
    """
    Étape 1: Charge un fichier depuis MinIO et retourne un aperçu des données brutes
    """
    try:
        minio_client = MinioClient()

        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404,
                detail=f"Fichier {request.file_path} introuvable dans le bucket {request.bucket_name}",
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)

        loader = DataLoader(
            file_buffer=file_buffer,
            data_type=request.data_type,
        )
        df = loader.load(format_type=request.format_type)

        # Sauvegarder les données brutes en JSON
        raw_data = {"dataframe": df.to_dict(orient="records"), "data_type": request.data_type}

        json_data = json.dumps(raw_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = f"loaded/{original_path.stem}_loaded.json"

        minio_client.put_file(
            request.bucket_name, output_path, json_buffer, len(json_data.encode("utf-8"))
        )

        return LoadResponse(
            success=True,
            message="Données chargées avec succès",
            loaded_file_path=output_path,
            data_preview=df.head(10).to_dict(orient="records"),
            columns=df.columns.tolist(),
            row_count=len(df),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du chargement: {str(e)}")


@router.post("/clean", response_model=CleanResponse)
async def clean_data(request: CleanRequest):
    """
    Étape 2: Nettoie les données (valeurs manquantes, normalisation, doublons)
    """
    try:
        minio_client = MinioClient()

        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404, detail=f"Fichier {request.file_path} introuvable"
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)
        data = json.loads(file_buffer.read().decode("utf-8"))
        df = pd.DataFrame(data["dataframe"])

        # Suppression des valeurs manquantes
        if request.remove_missing:
            df = df.dropna()

        # Normalisation des noms (minuscules, espaces supprimés)
        if request.normalize_names and "item" in df.columns:
            df["item"] = df["item"].astype(str).str.strip().str.lower()

        # Pour séquentiel: trier par timestamp si disponible
        if request.data_type == "sequential":
            if "timestamp" in df.columns:
                df = df.sort_values(
                    by=[
                        df.columns[0],
                        "timestamp",
                    ]  # Premier col = ID (transaction_id, sequence_id, UserID)
                )

            # Supprimer les doublons consécutifs pour séquentiel
            if request.remove_duplicates:
                group_col = df.columns[0]
                df = df.drop_duplicates(subset=[group_col, "item"], keep="first")

        cleaned_data = {
            "dataframe": df.to_dict(orient="records"),
            "data_type": request.data_type,
        }

        json_data = json.dumps(cleaned_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = f"cleaned/{original_path.stem.replace('_loaded', '')}_cleaned.json"

        minio_client.put_file(
            request.bucket_name, output_path, json_buffer, len(json_data.encode("utf-8"))
        )

        statistics = {
            "row_count": len(df),
            "columns": df.columns.tolist(),
            "missing_values_removed": request.remove_missing,
            "normalized": request.normalize_names,
        }

        return CleanResponse(
            success=True,
            message="Données nettoyées avec succès",
            cleaned_file_path=output_path,
            statistics=statistics,
            sample_data=df.head(10).to_dict(orient="records"),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du nettoyage: {str(e)}")


@router.post("/aggregate", response_model=AggregateResponse)
async def aggregate_data(request: AggregateRequest):
    """
    Étape 3: Agrège les données par transaction/utilisateur
    """
    try:
        minio_client = MinioClient()

        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404, detail=f"Fichier {request.file_path} introuvable"
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)
        data = json.loads(file_buffer.read().decode("utf-8"))
        df = pd.DataFrame(data["dataframe"])

        # Vérifier les colonnes requises
        required_cols = request.group_by_columns + [request.item_column]
        if request.timestamp_column:
            required_cols.append(request.timestamp_column)

        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400, detail=f"Colonnes manquantes: {missing_cols}"
            )

        # Agrégation selon le type
        if request.data_type == "transactional":
            # Grouper par les colonnes spécifiées et créer des ensembles d'items
            transactions = (
                df.groupby(request.group_by_columns)[request.item_column]
                .apply(lambda x: list(set(x)))
                .reset_index()
            )
            transactions.columns = list(request.group_by_columns) + ["items"]
            transaction_list = transactions["items"].tolist()

        else:  # sequential
            # Grouper et garder l'ordre (potentiellement trié par timestamp)
            if request.timestamp_column and request.timestamp_column in df.columns:
                df = df.sort_values(by=request.group_by_columns + [request.timestamp_column])

            transactions = (
                df.groupby(request.group_by_columns)[request.item_column]
                .apply(list)
                .reset_index()
            )
            transactions.columns = list(request.group_by_columns) + ["items"]
            transaction_list = transactions["items"].tolist()

        # Calculer statistiques
        all_items = [item for trans in transaction_list for item in trans]
        unique_items = set(all_items)

        statistics = {
            "data_type": request.data_type,
            "number_transactions": len(transaction_list),
            "number_unique_items": len(unique_items),
            "avg_length": sum(len(t) for t in transaction_list) / len(transaction_list)
            if transaction_list
            else 0,
            "min_length": min(len(t) for t in transaction_list) if transaction_list else 0,
            "max_length": max(len(t) for t in transaction_list) if transaction_list else 0,
        }

        # Sauvegarder
        aggregated_data = {
            "transactions": transaction_list,
            "data_type": request.data_type,
            "statistics": statistics,
        }

        json_data = json.dumps(aggregated_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = f"aggregated/{original_path.stem.replace('_cleaned', '')}_aggregated.json"

        minio_client.put_file(
            request.bucket_name, output_path, json_buffer, len(json_data.encode("utf-8"))
        )

        sample_transactions = transaction_list[:5] if len(transaction_list) >= 5 else transaction_list

        return AggregateResponse(
            success=True,
            message="Données agrégées avec succès",
            aggregated_file_path=output_path,
            statistics=statistics,
            sample_transactions=sample_transactions,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de l'agrégation: {str(e)}"
        )


@router.post("/transform", response_model=TransformResponse)
async def transform_data(request: TransformRequest):
    """
    Étape 4: Transforme les données (binarisation, filtrage longueur, segmentation)
    """
    try:
        minio_client = MinioClient()

        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404, detail=f"Fichier {request.file_path} introuvable"
            )

        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)
        data = json.loads(file_buffer.read().decode("utf-8"))
        transactions = data["transactions"]

        transformer = DataTransformer()

        # Filtrer par longueur minimale
        filtered_transactions = [
            trans for trans in transactions if len(trans) >= request.min_length
        ]

        # Pour séquentiel: tronquer ou segmenter si trop long
        if request.data_type == "sequential" and request.max_sequence_length:
            segmented = []
            for seq in filtered_transactions:
                if len(seq) > request.max_sequence_length:
                    # Segmenter en chunks
                    for i in range(0, len(seq), request.max_sequence_length):
                        chunk = seq[i : i + request.max_sequence_length]
                        if len(chunk) >= request.min_length:
                            segmented.append(chunk)
                else:
                    segmented.append(seq)
            filtered_transactions = segmented

        # Calculer statistiques finales
        all_items = [item for trans in filtered_transactions for item in trans]
        unique_items = set(all_items)

        statistics = {
            "data_type": request.data_type,
            "number_transactions": len(filtered_transactions),
            "number_unique_items": len(unique_items),
            "avg_length": (
                sum(len(t) for t in filtered_transactions) / len(filtered_transactions)
                if filtered_transactions
                else 0
            ),
            "min_length": (
                min(len(t) for t in filtered_transactions) if filtered_transactions else 0
            ),
            "max_length": (
                max(len(t) for t in filtered_transactions) if filtered_transactions else 0
            ),
            "total_items": len(all_items),
        }

        # Sauvegarder
        transformed_data = {
            "transactions": filtered_transactions,
            "data_type": request.data_type,
            "statistics": statistics,
        }

        json_data = json.dumps(transformed_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))

        original_path = Path(request.file_path)
        output_path = (
            f"preprocessed/{original_path.stem.replace('_aggregated', '')}_preprocessed.json"
        )

        minio_client.put_file(
            request.bucket_name, output_path, json_buffer, len(json_data.encode("utf-8"))
        )

        sample_transactions = (
            filtered_transactions[:5]
            if len(filtered_transactions) >= 5
            else filtered_transactions
        )

        return TransformResponse(
            success=True,
            message="Données transformées avec succès",
            transformed_file_path=output_path,
            statistics=statistics,
            sample_transactions=sample_transactions,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors de la transformation: {str(e)}"
        )


# ===== Legacy endpoint (deprecated) =====
# ===== Legacy endpoint (deprecated) =====
@router.post("/load-legacy", response_model=PreprocessResponse, deprecated=True)
async def preprocess_data(request: PreprocessRequest):
    """
    [DEPRECATED] Utiliser les endpoints /load, /clean, /aggregate, /transform séparément
    Charge et préprocesse un fichier depuis MinIO (ancien endpoint monolithique)
    """
    try:
        # Initialiser le client MinIO
        minio_client = MinioClient()

        # Vérifier si le fichier existe
        if not minio_client.file_exists(request.bucket_name, request.file_path):
            raise HTTPException(
                status_code=404,
                detail=f"Fichier {request.file_path} introuvable dans le bucket {request.bucket_name}",
            )

        # Récupérer le fichier depuis MinIO
        file_buffer = minio_client.get_file(request.bucket_name, request.file_path)

        # Charger les données
        loader = DataLoader(
            file_buffer=file_buffer,
            data_type=request.data_type,
        )
        loader.load(format_type=request.format_type)

        # Convertir en transactions/sequences
        if request.data_type == "transactional":
            data = loader.to_transactions()
        else:
            data = loader.to_sequences()

        # Appliquer les transformations
        transformer = DataTransformer()
        cleaned_data = transformer.clean_transactions(
            data,
            min_length=request.min_length,
            remove_duplicates=request.remove_duplicates,
        )

        # Calculer les statistiques
        all_items = [item for trans in cleaned_data for item in trans]
        unique_items = set(all_items)

        statistics = {
            "data_type": request.data_type,
            "number_transactions": len(cleaned_data),
            "number_unique_items": len(unique_items),
            "avg_length": (
                sum(len(trans) for trans in cleaned_data) / len(cleaned_data)
                if cleaned_data
                else 0
            ),
            "min_length": min(len(trans) for trans in cleaned_data) if cleaned_data else 0,
            "max_length": max(len(trans) for trans in cleaned_data) if cleaned_data else 0,
            "total_items": len(all_items),
        }

        # Prendre un échantillon pour l'affichage
        sample_transactions = cleaned_data[:5] if len(cleaned_data) >= 5 else cleaned_data

        # Sauvegarder le dataset préprocessé dans MinIO
        preprocessed_data = {
            "data_type": request.data_type,
            "transactions": cleaned_data,
            "statistics": statistics,
        }
        
        # Convertir en JSON et créer un buffer
        json_data = json.dumps(preprocessed_data, ensure_ascii=False, indent=2)
        json_buffer = BytesIO(json_data.encode("utf-8"))
        
        # Générer le chemin de sortie
        original_path = Path(request.file_path)
        output_path = f"preprocessed/{original_path.stem}_preprocessed.json"
        
        # Upload vers MinIO
        minio_client.put_file(
            request.bucket_name,
            output_path,
            json_buffer,
            len(json_data.encode("utf-8"))
        )

        return PreprocessResponse(
            success=True,
            message="Données chargées et préprocessées avec succès",
            preprocessed_file_path=output_path,
            statistics=statistics,
            sample_transactions=sample_transactions,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erreur lors du preprocessing: {str(e)}"
        )
