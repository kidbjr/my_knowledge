import logging
import uuid

from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User

logger = logging.getLogger("myknowledge.user_service")


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: str) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def user_count(db: Session) -> int:
    return db.query(User).count()


def invite_user(db: Session, email: str, invited_by: str) -> User:
    """Create a user with status='invited'. They will activate via registration."""
    existing = get_user_by_email(db, email)
    if existing:
        raise ValueError("该邮箱已存在")
    user = User(
        id=str(uuid.uuid4()),
        email=email,
        display_name=email.split("@")[0],
        role="member",
        status="invited",
        invited_by=invited_by,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"邀请用户: {email}, 邀请人={invited_by}")
    return user


def activate_user(db: Session, user: User, display_name: str, password: str) -> User:
    """Activate an invited user by setting their password and name."""
    user.display_name = display_name
    user.hashed_password = hash_password(password)
    user.status = "active"
    db.commit()
    db.refresh(user)
    logger.info(f"用户激活: {user.email}")
    return user


def create_first_admin(
    db: Session, email: str, display_name: str, password: str
) -> User:
    user = User(
        id=str(uuid.uuid4()),
        email=email,
        display_name=display_name,
        role="admin",
        status="active",
        hashed_password=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"管理员创建: {user.email}")
    return user


def set_password(db: Session, user: User, password: str) -> None:
    user.hashed_password = hash_password(password)
    db.commit()


def update_user(db: Session, user: User, display_name: str) -> User:
    user.display_name = display_name
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user: User, old_password: str, new_password: str) -> bool:
    if user.hashed_password and not verify_password(old_password, user.hashed_password):
        return False
    user.hashed_password = hash_password(new_password)
    db.commit()
    return True


def list_users(db: Session, skip: int = 0, limit: int = 50) -> tuple[list[User], int]:
    total = db.query(User).count()
    items = db.query(User).order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    return items, total


def list_invited_users(db: Session, skip: int = 0, limit: int = 50) -> tuple[list[User], int]:
    q = db.query(User).filter(User.status == "invited")
    total = q.count()
    items = q.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    return items, total
