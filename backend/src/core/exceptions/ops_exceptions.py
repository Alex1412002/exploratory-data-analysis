class SequentialOPSError(Exception):
    """
    Base exception for sequential output pattern sampling errors
    """

    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class SequentialOPSInvalidDataTypeError(SequentialOPSError):
    """
    Raised when data type is not sequential
    """

    def __init__(
        self, message: str = "Sequential mining requires sequential data type"
    ):
        super().__init__(message, 700)


class SequentialOPSInvalidDataFrameError(SequentialOPSError):
    """
    Raised when dataframe is None or empty
    """

    def __init__(self, message: str = "DataFrame is None or empty"):
        super().__init__(message, 701)


class SequentialOPSInvalidAlgorithmError(SequentialOPSError):
    """
    Raised when algorithm is not supported
    """

    def __init__(self, message: str = "Unsupported algorithm for sequential mining"):
        super().__init__(message, 702)


class SequentialOPSAlgorithmNotImplementedError(SequentialOPSError):
    """
    Raised when algorithm is not yet implemented
    """

    def __init__(self, message: str = "Algorithm not yet implemented"):
        super().__init__(message, 703)


class SequentialOPSExecutionError(SequentialOPSError):
    """
    Raised when mining execution fails
    """

    def __init__(self, message: str = "Failed to execute sequential mining"):
        super().__init__(message, 704)


class SequentialOPSInvalidMinSupportError(SequentialOPSError):
    """
    Raised when min_support parameter is invalid
    """

    def __init__(self, message: str = "Invalid min_support parameter"):
        super().__init__(message, 705)


class TransactionalOPSError(Exception):
    """
    Base exception for transactional output pattern sampling errors
    """

    def __init__(self, message: str, error_code: int):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class TransactionalOPSInvalidDataTypeError(TransactionalOPSError):
    """
    Raised when data type is not transactional
    """

    def __init__(
        self, message: str = "Transactional mining requires transactional data type"
    ):
        super().__init__(message, 706)


class TransactionalOPSInvalidDataFrameError(TransactionalOPSError):
    """
    Raised when dataframe is None or empty
    """

    def __init__(self, message: str = "DataFrame is None or empty"):
        super().__init__(message, 707)


class TransactionalOPSInvalidAlgorithmError(TransactionalOPSError):
    """
    Raised when algorithm is not supported
    """

    def __init__(self, message: str = "Unsupported algorithm for transactional mining"):
        super().__init__(message, 708)


class TransactionalOPSAlgorithmNotImplementedError(TransactionalOPSError):
    """
    Raised when algorithm is not yet implemented
    """

    def __init__(self, message: str = "Algorithm not yet implemented"):
        super().__init__(message, 709)


class TransactionalOPSMiningExecutionError(TransactionalOPSError):
    """
    Raised when mining execution fails
    """

    def __init__(self, message: str = "Failed to execute transactional mining"):
        super().__init__(message, 710)


class TransactionalOPSInvalidMinSupportError(TransactionalOPSError):
    """
    Raised when min_support parameter is invalid
    """

    def __init__(self, message: str = "Invalid min_support parameter"):
        super().__init__(message, 711)
