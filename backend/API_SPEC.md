# API Endpoint Specification

## Base URL
`http://localhost:8001`

---

## Available Endpoints

### 1. Root - API Entrypoint
**GET** `/`

#### Description
Main API entrypoint that returns basic information.

#### Request
- **Method**: GET
- **Parameters**: None
- **Body**: None

#### Response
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

### 2. Health Check - Service Status
**GET** `/health`

#### Description
Health check endpoint to verify backend service is operational.

#### Request
- **Method**: GET
- **Parameters**: None
- **Body**: None

#### Response
- **Status**: 200 OK
- **Content-Type**: application/json

```json
{
    "status": "healthy",
    "timestamp": "2025-11-12T14:30:00.123456",
    "service": "EDA Mining API"
}
```

---

## Preprocessing Pipeline

The preprocessing pipeline consists of 3 sequential steps:

### 3. Step 1: Clean - Data Cleaning
**POST** `/preprocessing/clean`

#### Description
Cleans data by removing missing values, normalizing item names, removing duplicates, and filtering by minimum transaction length.

#### Request
- **Method**: POST
- **Content-Type**: application/json

#### Body
```json
{
    "bucket_name": "eda",
    "file_path": "datasets/transactions.csv.txt",
    "data_type": "transactional",
    "format_type": "auto",
    "min_length": 1,
    "remove_duplicates": true,
    "remove_missing": true,
    "normalize_names": true
}
```

#### Body Parameters
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| bucket_name | string | Yes | MinIO bucket name |
| file_path | string | Yes | File path in the bucket |
| data_type | string | No | Type: "transactional" or "sequential" (default: "transactional") |
| format_type | string | No | Format: "csv", "transaction", "basket", "auto" (default: "auto") |
| min_length | integer | No | Minimum transaction/sequence length (default: 1) |
| remove_duplicates | boolean | No | Remove duplicate items in transactions (default: true) |
| remove_missing | boolean | No | Remove missing values (default: true) |
| normalize_names | boolean | No | Normalize item names (lowercase, remove whitespace) (default: true) |

#### Response
```json
{
    "success": true,
    "message": "Data successfully cleaned",
    "cleaned_file_path": "cleaned/transactions_cleaned.txt",
    "statistics": {
        "row_count": 950,
        "columns": ["transaction_id", "item"],
        "missing_values_removed": true,
        "normalized": true
    },
    "sample_data": [
        {"transaction_id": 0, "item": "bread"},
        {"transaction_id": 0, "item": "milk"}
    ]
}
```

---

### 4. Step 2: Aggregate - Data Aggregation
**POST** `/preprocessing/aggregate`

#### Description
Aggregates data by transaction/user according to specified columns.

**Transactional**: Groups by transaction_id to create item sets.
**Sequential**: Groups by user_id and orders by timestamp to create ordered sequences.

#### Request
- **Method**: POST
- **Content-Type**: application/json

#### Body - Transactional Example
```json
{
    "bucket_name": "eda",
    "file_path": "cleaned/transactions_cleaned.txt",
    "data_type": "transactional",
    "format_type": "auto",
    "group_by_column": "transaction_id",
    "item_column": "item",
    "order_by_column": null
}
```

#### Body - Sequential Example
```json
{
    "bucket_name": "eda",
    "file_path": "cleaned/sequences_cleaned.txt",
    "data_type": "sequential",
    "format_type": "auto",
    "group_by_column": "user_id",
    "item_column": "page",
    "order_by_column": "timestamp"
}
```

#### Body Parameters
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| bucket_name | string | Yes | MinIO bucket name |
| file_path | string | Yes | Path to cleaned file |
| data_type | string | No | Type: "transactional" or "sequential" (default: "transactional") |
| format_type | string | No | Format: "csv", "transaction", "basket", "auto" (default: "auto") |
| group_by_column | string | Yes | Column to group by (e.g., "transaction_id", "user_id") |
| item_column | string | Yes | Column containing items/events |
| order_by_column | string | No | Column to order by for sequential data (e.g., "timestamp") |

#### Response
```json
{
    "success": true,
    "message": "Data successfully aggregated",
    "aggregated_file_path": "aggregated/transactions_aggregated.txt",
    "statistics": {
        "row_count": 100,
        "columns": ["transaction_id", "items"]
    },
    "sample_data": [
        {"transaction_id": 0, "items": ["bread", "milk", "butter"]},
        {"transaction_id": 1, "items": ["bread", "coffee"]}
    ]
}
```

---

### 5. Step 3: Binarize - Binary Matrix Transformation
**POST** `/preprocessing/binarize`

#### Description
Transforms aggregated data into a binary matrix where rows represent transactions/sequences and columns represent items. Cell values are 1 if item is present, 0 otherwise.

#### Request
- **Method**: POST
- **Content-Type**: application/json

#### Body
```json
{
    "bucket_name": "eda",
    "file_path": "aggregated/transactions_aggregated.txt",
    "data_type": "transactional",
    "format_type": "auto",
    "transaction_column": "transaction_id",
    "item_columns": ["item"]
}
```

#### Body Parameters
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| bucket_name | string | Yes | MinIO bucket name |
| file_path | string | Yes | Path to aggregated file |
| data_type | string | No | Type: "transactional" or "sequential" (default: "transactional") |
| format_type | string | No | Format: "csv", "transaction", "basket", "auto" (default: "auto") |
| transaction_column | string | Yes | Column name containing transaction/sequence IDs |
| item_columns | list[string] | Yes | List of columns containing items |

#### Response
```json
{
    "success": true,
    "message": "Data successfully transformed into binary matrix",
    "binarized_file_path": "binary_matrices/transactions_binary_matrix.txt",
    "statistics": {
        "row_count": 100,
        "columns": ["bread", "milk", "butter", "coffee"]
    },
    "sample_data": [
        {"bread": 1, "milk": 1, "butter": 1, "coffee": 0},
        {"bread": 1, "milk": 0, "butter": 0, "coffee": 1}
    ]
}
```

---

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
    "detail": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
    "detail": "Non existent file {file_path} in the bucket {bucket_name}"
}
```

### 422 Unprocessable Content
```json
{
    "detail": "A parameter value might be null"
}
```

### 500 Internal Server Error
```json
{
    "detail": "Error while processing: {error_message}"
}
```

---

## Data Flow

```
Raw Data (CSV/TXT)
    ↓
[1. Clean] → Cleaned Data (TXT)
    ↓
[2. Aggregate] → Aggregated Data (TXT)
    ↓
[3. Binarize] → Binary Matrix (TXT)
```

---

## Notes

- All files are stored in MinIO S3-compatible storage
- The `format_type` parameter with value "auto" automatically detects the file format
- For transactional data: each transaction is a set of items (no order)
- For sequential data: each sequence is an ordered list of items
- Cleaned files use CSV format with .txt extension
- All preprocessing responses include sample data (first 10 rows) for verification
