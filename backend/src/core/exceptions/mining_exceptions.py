class MiningSequentialError(Exception):
    """
    Base exception for sequential mining errors
    """

    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class SequentialInvalidDataTypeError(MiningSequentialError):
    """
    Raised when data type is not sequential
    """

    def __init__(
        self, message: str = "Sequential mining requires sequential data type"
    ):
        super().__init__(message, 700)


class SequentialInvalidDataFrameError(MiningSequentialError):
    """
    Raised when dataframe is None or empty
    """

    def __init__(self, message: str = "DataFrame is None or empty"):
        super().__init__(message, 701)


class SequentialInvalidAlgorithmError(MiningSequentialError):
    """
    Raised when algorithm is not supported
    """

    def __init__(self, message: str = "Unsupported algorithm for sequential mining"):
        super().__init__(message, 702)


class SequentialAlgorithmNotImplementedError(MiningSequentialError):
    """
    Raised when algorithm is not yet implemented
    """

    def __init__(self, message: str = "Algorithm not yet implemented"):
        super().__init__(message, 703)


class SequentialMiningExecutionError(MiningSequentialError):
    """
    Raised when mining execution fails
    """

    def __init__(self, message: str = "Failed to execute sequential mining"):
        super().__init__(message, 704)


class SequentialInvalidMinSupportError(MiningSequentialError):
    """
    Raised when min_support parameter is invalid
    """

    def __init__(self, message: str = "Invalid min_support parameter"):
        super().__init__(message, 705)


class MiningTransactionalError(Exception):
    """
    Base exception for transactional mining errors
    """

    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class TransactionalInvalidDataTypeError(MiningTransactionalError):
    """
    Raised when data type is not transactional
    """

    def __init__(
        self, message: str = "Transactional mining requires transactional data type"
    ):
        super().__init__(message, 706)


class TransactionalInvalidDataFrameError(MiningTransactionalError):
    """
    Raised when dataframe is None or empty
    """

    def __init__(self, message: str = "DataFrame is None or empty"):
        super().__init__(message, 707)


class TransactionalInvalidAlgorithmError(MiningTransactionalError):
    """
    Raised when algorithm is not supported
    """

    def __init__(self, message: str = "Unsupported algorithm for transactional mining"):
        super().__init__(message, 708)


class TransactionalAlgorithmNotImplementedError(MiningTransactionalError):
    """
    Raised when algorithm is not yet implemented
    """

    def __init__(self, message: str = "Algorithm not yet implemented"):
        super().__init__(message, 709)


class TransactionalMiningExecutionError(MiningTransactionalError):
    """
    Raised when mining execution fails
    """

    def __init__(self, message: str = "Failed to execute transactional mining"):
        super().__init__(message, 710)


class TransactionalInvalidMinSupportError(MiningTransactionalError):
    """
    Raised when min_support parameter is invalid
    """

    def __init__(self, message: str = "Invalid min_support parameter"):
        super().__init__(message, 711)
