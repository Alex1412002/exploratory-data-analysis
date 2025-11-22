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
    "cleaned_file_path": "cleaned/transactions_cleaned.json",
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

#### Error responses

##### 400 Bad Request
```json
{
    "detail": "Invalid request parameters"
}
```

##### 404 Not Found
```json
{
    "detail": "Non existent file {file_path} in the bucket {bucket_name}"
}
```

##### 405 Missing Value Error
```json
{
    "detail": "Failed to remove missing values: {specific_error}"
}
```
**Cause**: Error during removal of missing values (NaN, empty values)  
**Action**: Check data quality, reduce dataset size if memory issues

##### 406 Normalization Error
```json
{
    "detail": "Column 'item' not found in dataframe"
}
```
**Cause**: Error during item name normalization  
**Action**: Verify 'item' column exists in your data

##### 407 Duplicate Removal Error
```json
{
    "detail": "Failed to remove duplicates: {specific_error}"
}
```
**Cause**: Error during duplicate removal (sequential data)  
**Action**: Verify data structure is valid for sequential type

##### 408 Length Filter Error
```json
{
    "detail": "Failed to filter by minimum length: {specific_error}"
}
```
**Cause**: Error when filtering by minimum transaction length  
**Action**: Try lower min_length value or check transaction IDs

##### 409 Invalid DataFrame Error
```json
{
    "detail": "DataFrame is None or empty"
}
```
**Cause**: Invalid or corrupted dataframe structure  
**Action**: Check file format and ensure file is not empty

##### 422 Unprocessable Content
```json
{
    "detail": "A parameter value might be null"
}
```

##### 500 Internal Server Error
```json
{
    "detail": "Error while processing: {error_message}"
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
    "file_path": "cleaned/transactions_cleaned.json",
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
    "file_path": "cleaned/sequences_cleaned.json",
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
    "aggregated_file_path": "aggregated/transactions_aggregated.json",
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

#### Error responses

##### 470 Invalid DataFrame Error
```json
{
    "detail": "DataFrame is None or empty"
}
```
**Cause**: Invalid or corrupted dataframe structure  
**Action**: Check file format and ensure file is not empty

##### 471 Missing Column Error
```json
{
    "detail": "Column 'transaction_id' not found in DataFrame"
}
```
**Cause**: Required column is missing from the dataframe  
**Action**: Verify group_by_column, item_column, and order_by_column names match your data

##### 472 Invalid Data Type Error
```json
{
    "detail": "data_type must be 'transactional' or 'sequential', got 'invalid'"
}
```
**Cause**: Invalid data_type parameter value  
**Action**: Use either "transactional" or "sequential" for data_type

##### 473 Grouping Error
```json
{
    "detail": "Failed to group data: {specific_error}"
}
```
**Cause**: Error during grouping operation  
**Action**: Verify data structure and column types are compatible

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
    "file_path": "aggregated/transactions_aggregated.json",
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
    "binarized_file_path": "binary_matrices/transactions_binary_matrix.json",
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

#### Error responses

##### 480 Invalid DataFrame Error
```json
{
    "detail": "DataFrame is None or empty"
}
```
**Cause**: Invalid or corrupted dataframe structure  
**Action**: Check file format and ensure file is not empty

##### 481 Missing Column Error
```json
{
    "detail": "Column 'transaction_id' not found in DataFrame"
}
```
**Cause**: Required column is missing from the dataframe  
**Action**: Verify transaction_column and item_columns names match your data

##### 482 Pivot Error
```json
{
    "detail": "Failed to create binary matrix: {specific_error}"
}
```
**Cause**: Error during pivot table creation  
**Action**: Check data structure and ensure compatible types for binarization

---


## Data Flow

```
Raw Data (CSV/TXT)
    ↓
[1. Clean] → Cleaned Data (JSON) - transaction_id, item
    ↓
[2. Aggregate] → Aggregated Data (JSON) - transaction_id, items[] (FOR UI DISPLAY)
    ↓
[3. Binarize] → Binary Matrix (JSON) - Binary matrix format (FOR VISUALIZATION)
```

**Important**: 
- Use **cleaned JSON files** with `DataLoader.load_for_mining()` for mining algorithms
- Use **aggregated/binary files** for UI display and visualization only

---

## Notes

- All files are stored in MinIO S3-compatible storage
- **All preprocessing outputs are saved as JSON** to preserve data structures (lists, arrays)
- The `format_type` parameter with value "auto" automatically detects the file format (JSON, CSV, etc.)
- For transactional data: each transaction is a set of items (no order)
- For sequential data: each sequence is an ordered list of items
- All preprocessing responses include sample data (first 10 rows) for verification
- **For mining algorithms**: Always use `DataLoader.load_for_mining()` with cleaned JSON files
- **For UI display**: Use aggregated or binary matrix JSON files
