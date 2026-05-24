from fastapi import APIRouter, HTTPException, status

from app.core.security import authenticate_user, create_access_token
from app.schemas.auth import LoginRequest
from app.schemas.base import api_response

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
async def login(body: LoginRequest):
    if not authenticate_user(body.username, body.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    token = create_access_token({"sub": body.username})
    return api_response(data={"access_token": token, "token_type": "bearer"})


@router.post("/logout")
async def logout():
    # 一期无状态，前端直接丢弃 token 即可
    return api_response(message="ok")
