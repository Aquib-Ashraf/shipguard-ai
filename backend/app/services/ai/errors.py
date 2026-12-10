class AIPlanningError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        http_status: int = 502,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


class GeminiConfigurationError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_not_configured",
            message="Gemini API credentials are not configured.",
            http_status=503,
        )


class GeminiAuthenticationError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_authentication_failed",
            message="Gemini authentication failed.",
            http_status=503,
        )


class GeminiRateLimitError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_rate_limited",
            message="Gemini usage limit reached. Try again later.",
            http_status=429,
        )


class GeminiTimeoutError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_timeout",
            message="Gemini did not respond within the allowed time.",
            http_status=504,
        )


class GeminiRequestError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_request_failed",
            message="Gemini rejected the generation request.",
            http_status=502,
        )


class GeminiUnavailableError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_unavailable",
            message="Gemini is temporarily unavailable.",
            http_status=503,
        )


class GeminiInvalidResponseError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="gemini_invalid_response",
            message="Gemini returned an invalid or incomplete response.",
            http_status=502,
        )


class TestPlanValidationError(AIPlanningError):
    def __init__(self):
        super().__init__(
            code="ai_plan_validation_failed",
            message="The generated test plan failed validation.",
            http_status=502,
        )
