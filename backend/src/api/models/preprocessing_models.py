from pydantic import BaseModel, Field


class PreprocessRequest(BaseModel):
    """
    Preprocessing request
    """

    bucket_name: str = Field(..., description="Nom du bucket MinIO")
    file_path: str = Field(..., description="Chemin du fichier dans le bucket")
    data_type: str = Field(
        default="transactional",
        description="Data type: 'transactional' or 'sequential'",
    )
    format_type: str = Field(
        default="auto", description="File format: 'csv', 'transaction', 'basket'"
    )
    min_length: int = Field(default=1, description="Transactions minimal length")
    remove_duplicates: bool = Field(
        default=True, description="Delete duplicata in transactions"
    )
    remove_missing: bool = Field(
        default=True, description="Supprimer les valeurs manquantes"
    )
    normalize_names: bool = Field(
        default=True, description="Uniformiser les noms des items"
    )

    group_by_columns: list[str] = Field(
        ...,
        description="Colonnes pour grouper (ex: ['ClientID', 'Date'] ou ['UserID'])",
    )
    item_column: str = Field(..., description="Colonne contenant les items/events")
    timestamp_column: str | None = Field(
        default=None, description="Colonne timestamp (pour séquentiel)"
    )

    binarize: bool = Field(
        default=False, description="Binariser les colonnes numériques (transactionnel)"
    )
    numerical_columns: list[str] | None = Field(
        default=None, description="Colonnes numériques à binariser"
    )
    max_sequence_length: int | None = Field(
        default=None, description="Longueur max des séquences (pour séquentiel)"
    )
    min_length: int = Field(
        default=1, description="Longueur minimale des transactions/séquences"
    )


class PreprocessResponse(BaseModel):
    """
    Response after preprocessing
    """

    success: bool
    message: str
    preprocessed_file_path: str
    statistics: dict
    sample_transactions: list
