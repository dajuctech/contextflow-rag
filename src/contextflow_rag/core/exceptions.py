class ApplicationError(Exception):
    status_code = 400
    code = "invalid_request"


class PermissionDenied(ApplicationError):
    status_code = 403
    code = "forbidden"


class NotFound(ApplicationError):
    status_code = 404
    code = "not_found"


class Conflict(ApplicationError):
    status_code = 409
    code = "conflict"


class IngestionError(ApplicationError):
    code = "ingestion_failed"


class GenerationError(ApplicationError):
    status_code = 503
    code = "generation_unavailable"
