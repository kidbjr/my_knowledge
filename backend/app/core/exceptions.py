from http import HTTPStatus


class MyKnowledgeError(Exception):
    def __init__(self, message: str, *, code: int = 1, status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(MyKnowledgeError):
    def __init__(self, message: str = "资源不存在"):
        super().__init__(message, code=404, status_code=HTTPStatus.NOT_FOUND)


class AuthError(MyKnowledgeError):
    def __init__(self, message: str = "认证失败"):
        super().__init__(message, code=401, status_code=HTTPStatus.UNAUTHORIZED)


class ValidationError(MyKnowledgeError):
    def __init__(self, message: str = "参数校验失败"):
        super().__init__(message, code=400, status_code=HTTPStatus.BAD_REQUEST)


class ExternalServiceError(MyKnowledgeError):
    def __init__(self, message: str = "外部服务异常"):
        super().__init__(message, code=502, status_code=HTTPStatus.BAD_GATEWAY)
