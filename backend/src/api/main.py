from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .preprocessing import router as preprocessing_router

app = FastAPI(title="EDA Mining API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# register routes
app.include_router(preprocessing_router)


@app.get("/")
async def root():
    """
    API entrypoint
    """
    return {"message": "EDA Mining API", "version": "1.0.0", "status": "running"}


@app.get("/health")
async def health_check():
    """
    Backend state endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "EDA Mining API",
    }


# @app.post("/preprocessing", response_model=PreprocessResponse)
# async def preprocess_data(request: PreprocessRequest):
#     """
#     Dataset preprocesssing
#     """
#     try:
#         minio_client = MinioClient()
#
#         # loading
#         if not minio_client.file_exists(request.bucket_name, request.file_path):
#             raise HTTPException(
#                 status_code=404,
#                 detail=f"Non existent file {request.file_path} in the bucket {request.bucket_name}",
#             )
#
#         file_buffer = minio_client.get_file(request.bucket_name, request.file_path)
#
#         # Charger les données
#         loader = DataLoader(
#             file_buffer=file_buffer,
#             data_type=request.data_type,
#         )
#         df = loader.load(format_type=request.format_type)
#         data = json.loads(file_buffer.read().decode("utf-8"))
#         df = pd.DataFrame(data["dataframe"])
#
#         transformer = DataTransformer()
#
#         df = transformer.cleaning(
#             df,
#             request.min_length,
#             request.remove_duplicates,
#             request.remove_missing,
#             request.normalize_names,
#             request.data_type,
#         )
#
#         if request.data_type == "transactional":
#             binary_matrix = transformer.binarize(df, request.transaction_column, request.item_columns)
#         elif request.data_type == "sequential":
#
#
#         required_cols = request.group_by_columns + [request.item_column]
#
#         missing_cols = [col for col in required_cols if col not in df.columns]
#         if missing_cols:
#             raise HTTPException(
#                 status_code=400, detail=f"Missing columns: {missing_cols}"
#             )
#
#         if request.data_type == "transactional":
#             # grouping by specified columns and creating items sets
#             transactions = (
#                 df.groupby(request.group_by_columns)[request.item_column]
#                 .apply(lambda x: list(set(x)))
#                 .reset_index()
#             )
#             transactions.columns = list(request.group_by_columns) + ["items"]
#             transaction_list = transactions["items"].tolist()
#
#         else:
#             # grouping and keep order
#             if request.timestamp_column and request.timestamp_column in df.columns:
#                 df = df.sort_values(
#                     by=request.group_by_columns + [request.timestamp_column]
#                 )
#
#             transactions = (
#                 df.groupby(request.group_by_columns)[request.item_column]
#                 .apply(list)
#                 .reset_index()
#             )
#             transactions.columns = list(request.group_by_columns) + ["items"]
#             transaction_list = transactions["items"].tolist()
#
#         all_items = [item for trans in transaction_list for item in trans]
#         unique_items = set(all_items)
#
#         # Pour séquentiel: tronquer ou segmenter si trop long
#         if request.data_type == "sequential" and request.max_sequence_length:
#             segmented = []
#             for seq in filtered_transactions:
#                 if len(seq) > request.max_sequence_length:
#                     # Segmenter en chunks
#                     for i in range(0, len(seq), request.max_sequence_length):
#                         chunk = seq[i : i + request.max_sequence_length]
#                         if len(chunk) >= request.min_length:
#                             segmented.append(chunk)
#                 else:
#                     segmented.append(seq)
#             filtered_transactions = segmented
#
#         # Calculer statistiques finales
#         all_items = [item for trans in filtered_transactions for item in trans]
#         unique_items = set(all_items)
#
#         statistics = {
#             "data_type": request.data_type,
#             "number_transactions": len(filtered_transactions),
#             "number_unique_items": len(unique_items),
#             "avg_length": (
#                 sum(len(t) for t in filtered_transactions) / len(filtered_transactions)
#                 if filtered_transactions
#                 else 0
#             ),
#             "min_length": (
#                 min(len(t) for t in filtered_transactions)
#                 if filtered_transactions
#                 else 0
#             ),
#             "max_length": (
#                 max(len(t) for t in filtered_transactions)
#                 if filtered_transactions
#                 else 0
#             ),
#             "total_items": len(all_items),
#         }
#
#         transformed_data = {
#             "transactions": filtered_transactions,
#             "data_type": request.data_type,
#             "statistics": statistics,
#         }
#
#         json_data = json.dumps(transformed_data, ensure_ascii=False, indent=2)
#         json_buffer = BytesIO(json_data.encode("utf-8"))
#
#         original_path = Path(request.file_path)
#         output_path = f"preprocessed/{original_path.stem.replace('_aggregated', '')}_preprocessed.json"
#
#         minio_client.put_file(
#             request.bucket_name,
#             output_path,
#             json_buffer,
#             len(json_data.encode("utf-8")),
#         )
#
#         sample_transactions = (
#             filtered_transactions[:5]
#             if len(filtered_transactions) >= 5
#             else filtered_transactions
#         )
#
#         return PreprocessResponse(
#             success=True,
#             message="Données transformées avec succès",
#             transformed_file_path=output_path,
#             statistics=statistics,
#             sample_transactions=sample_transactions,
#         )
#
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(
#             status_code=500, detail=f"Error while preprocessing: {str(e)}"
#         )
#
