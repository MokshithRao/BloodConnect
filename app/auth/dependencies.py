from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database.dependency import get_db
from app.models.user import User
from app.models.user_session import UserSession


def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Identify the logged-in user using the session ID stored in the browser cookie."""

    session_id = request.cookies.get("session_id")

    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please log in first"
        )

    user_session = db.query(UserSession).filter(
        UserSession.id == session_id
    ).first()

    if not user_session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session."
        )

    from datetime import datetime, timezone

    if user_session.expires_at.replace(tzinfo=timezone.utc) <= datetime.now(timezone.utc):
        db.delete(user_session)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again"
        )

    user = db.query(User).filter(
        User.id == user_session.user_id,
        User.is_active == True
    ).first()


    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not fount or inactive"
        )

    return user



def require_role(required_role: str):
    """Allow access only to users who have the required role."""

    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this resource."
            )

        return current_user
    return role_checker



