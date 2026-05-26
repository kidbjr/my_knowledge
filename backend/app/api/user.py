from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.base import api_response
from app.schemas.user import PasswordChange, UserOut, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["用户"])


def _to_out(user: User) -> dict:
    return UserOut(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        role=user.role,
        status=user.status,
        has_password=user.hashed_password is not None,
        created_at=user.created_at,
        updated_at=user.updated_at,
    ).model_dump(mode="json")


@router.get("/me")
async def get_me(user: User = Depends(get_current_user)):
    return api_response(data=_to_out(user))


@router.put("/me")
async def update_me(
    body: UserUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = user_service.update_user(db, user, body.display_name)
    return api_response(data=_to_out(user))


@router.put("/me/password")
async def change_my_password(
    body: PasswordChange,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if len(body.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="新密码长度不能少于6位",
        )
    if not user_service.change_password(db, user, body.old_password, body.new_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误",
        )
    return api_response(message="密码修改成功")
