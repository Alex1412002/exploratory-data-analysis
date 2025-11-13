class DataCleaningError(Exception):
    """
    Base exception for data cleaning errors
    """
    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class CleanMissingValueError(DataCleaningError):
    """
    Raised when removing missing values fails
    """
    def __init__(self, message: str = "Error while removing missing values"):
        super().__init__(message, 460)


class CleanNormalizationError(DataCleaningError):
    """
    Raised when normalizing item names fails
    """
    def __init__(self, message: str = "Error while normalizing item names"):
        super().__init__(message, 461)


class CleanDuplicateRemovalError(DataCleaningError):
    """
    Raised when removing duplicates fails
    """
    def __init__(self, message: str = "Error while removing duplicates"):
        super().__init__(message, 462)


class CleanLengthFilterError(DataCleaningError):
    """
    Raised when filtering by minimum length fails
    """
    def __init__(self, message: str = "Error while filtering by minimum length"):
        super().__init__(message, 463)


class CleanInvalidDataFrameError(DataCleaningError):
    """
    Raised when dataframe structure is invalid
    """
    def __init__(self, message: str = "Invalid dataframe structure"):
        super().__init__(message, 464)

class DataAggregationError(Exception):
    """
    Base exception for data aggregation errors
    """
    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class AggregateInvalidDataFrameError(DataAggregationError):
    """
    Raised when dataframe is None or empty
    """
    def __init__(self, message: str = "DataFrame is None or empty"):
        super().__init__(message, 470)


class AggregateMissingColumnError(DataAggregationError):
    """
    Raised when required column is missing
    """
    def __init__(self, message: str = "Required column not found in DataFrame"):
        super().__init__(message, 471)


class AggregateInvalidDataTypeError(DataAggregationError):
    """
    Raised when data_type is invalid
    """
    def __init__(self, message: str = "Invalid data_type parameter"):
        super().__init__(message, 472)


class AggregateGroupingError(DataAggregationError):
    """
    Raised when grouping operation fails
    """
    def __init__(self, message: str = "Failed to group data"):
        super().__init__(message, 473)


class DataBinarizationError(Exception):
    """
    Base exception for data binarization errors
    """
    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class BinarizeInvalidDataFrameError(DataBinarizationError):
    """
    Raised when dataframe is None or empty
    """
    def __init__(self, message: str = "DataFrame is None or empty"):
        super().__init__(message, 480)


class BinarizeMissingColumnError(DataBinarizationError):
    """
    Raised when required column is missing
    """
    def __init__(self, message: str = "Required column not found in DataFrame"):
        super().__init__(message, 481)


class BinarizePivotError(DataBinarizationError):
    """
    Raised when pivot operation fails
    """
    def __init__(self, message: str = "Failed to create binary matrix"):
        super().__init__(message, 482)