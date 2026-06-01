class AppError(Exception):
    status_code = 500
    message = "Error interno del servidor"

    def __init__(self, message: str | None = None):
        if message is not None:
            self.message = message


class BadRequestError(AppError):
    status_code = 400


class UnauthorizedError(AppError):
    status_code = 401


class ForbiddenError(AppError):
    status_code = 403


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409
