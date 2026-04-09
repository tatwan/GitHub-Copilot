class AppError(Exception):
    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(self.message)

class ValidationError(AppError):
    def __init__(self, message: str):
        super().__init__(message, code=422)

class DiscountError(AppError):
    def __init__(self, message: str):
        super().__init__(message, code=400)
