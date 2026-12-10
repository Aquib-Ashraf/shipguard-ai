from app.schemas.test_execution import ExecutionStatus


class TestingError(Exception):

    def __init__(
        self,
        code: str,
        message: str,
        status: ExecutionStatus,
    ):
        super().__init__(message)

        self.code = code
        self.message = message
        self.status = status


class InvalidTestError(TestingError):

    def __init__(self, code: str, message: str):
        super().__init__(
            code=code,
            message=message,
            status=ExecutionStatus.INVALID_TEST,
        )


class AssertionFailure(TestingError):

    def __init__(self, message: str):
        super().__init__(
            code="assertion_failed",
            message=message,
            status=ExecutionStatus.FAILED,
        )


class ExecutionInfrastructureError(TestingError):

    def __init__(self, code: str, message: str):
        super().__init__(
            code=code,
            message=message,
            status=ExecutionStatus.ERROR,
        )


class InconclusiveError(TestingError):

    def __init__(self, code: str, message: str):
        super().__init__(
            code=code,
            message=message,
            status=ExecutionStatus.INCONCLUSIVE,
        )
