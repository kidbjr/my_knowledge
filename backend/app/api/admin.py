from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.models.user import User
from app.schemas.base import api_response
from app.schemas.user import UserOut
from app.services import user_service

router = APIRouter(prefix="/admin", tags=["系统设置"])

_require_admin = Depends(get_current_admin)


def _user_to_out(user: User) -> dict:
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


# --- Users ---

@router.get("/users", dependencies=[_require_admin])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = user_service.list_users(db, skip=skip, limit=limit)
    return api_response(data={
        "items": [_user_to_out(u) for u in items],
        "total": total,
    })


# --- Invitations (operate on User with status='invited') ---

@router.post("/invitations", dependencies=[_require_admin])
async def invite_user(
    body: dict,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    email = body.get("email", "").strip()
    if not email:
        from app.core.exceptions import ValidationError
        raise ValidationError("邮箱不能为空")
    try:
        user = user_service.invite_user(db, email, admin.id)
        return api_response(data=_user_to_out(user))
    except ValueError as e:
        from app.core.exceptions import ValidationError
        raise ValidationError(str(e))


@router.get("/invitations", dependencies=[_require_admin])
async def list_invitations(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    items, total = user_service.list_invited_users(db, skip=skip, limit=limit)
    return api_response(data={
        "items": [_user_to_out(u) for u in items],
        "total": total,
    })


@router.delete("/invitations/{user_id}", dependencies=[_require_admin])
async def cancel_invitation(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.status == "invited").first()
    if user is None:
        from app.core.exceptions import NotFoundError
        raise NotFoundError("邀请不存在")
    db.delete(user)
    db.commit()
    return api_response(message="邀请已撤销")
