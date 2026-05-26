from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import create_access_token, verify_password
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    SetupPasswordRequest,
)
from app.schemas.base import api_response
from app.services import user_service

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
async def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = user_service.get_user_by_email(db, body.email)
    if user is None or user.status != "active" or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
        )
    if not verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
        )

    token = create_access_token({"sub": user.id, "role": user.role})
    return api_response(data={
        "access_token": token,
        "token_type": "bearer",
    })


@router.post("/register")
async def register(body: RegisterRequest, db: Session = Depends(get_db)):
    total_users = user_service.user_count(db)

    if total_users == 0:
        user = user_service.create_first_admin(
            db, email=body.email, display_name=body.display_name, password=body.password
        )
    else:
        invited = user_service.get_user_by_email(db, body.email)
        if invited is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该邮箱未被邀请，请联系管理员",
            )
        if invited.status == "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该邮箱已注册",
            )
        if invited.status != "invited":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该账号状态异常",
            )
        user = user_service.activate_user(
            db, invited, display_name=body.display_name, password=body.password
        )

    token = create_access_token({"sub": user.id, "role": user.role})
    return api_response(data={
        "access_token": token,
        "token_type": "bearer",
    })


@router.post("/setup-password")
async def setup_password(
    body: SetupPasswordRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.hashed_password is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码已设置，请使用修改密码功能",
        )
    if len(body.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码长度不能少于6位",
        )
    user_service.set_password(db, user, body.password)
    return api_response(message="密码设置成功")


@router.post("/logout")
async def logout():
    return api_response(message="ok")
