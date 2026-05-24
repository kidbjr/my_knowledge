from typing import Any


def api_response(*, data: Any = None, code: int = 0, message: str = "ok") -> dict:
    """统一响应格式 { code, data, message }"""
    return {"code": code, "data": data, "message": message}
