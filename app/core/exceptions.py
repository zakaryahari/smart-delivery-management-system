class BusinessError(Exception):
    status_code = 400
    code = "BUSINESS_ERROR"


class NotFoundError(BusinessError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(BusinessError):
    status_code = 409
    code = "CONFLICT"
