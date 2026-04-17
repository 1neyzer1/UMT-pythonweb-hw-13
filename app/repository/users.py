from __future__ import annotations
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate


def get_user_by_email(email: str, db: Session) -> User | None:
    """
    Retrieve a user from the database by email address.

    :param email: The email address of the user.
    :type email: str
    :param db: The database session.
    :type db: Session
    :return: The user object if found, otherwise None.
    :rtype: User | None
    """
    return db.scalar(select(User).where(User.email == email))


def create_user(body: UserCreate, hashed_password: str, db: Session) -> User:
    """
    Create a new user in the database.

    :param body: The validated user creation data.
    :type body: UserCreate
    :param hashed_password: The user's securely hashed password.
    :type hashed_password: str
    :param db: The database session.
    :type db: Session
    :return: The created user object.
    :rtype: User
    """
    new_user = User(
        username=body.username,
        email=body.email,
        hashed_password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def update_token(user: User, token: Optional[str], db: Session) -> None:
    """
    Update the refresh token for a given user.

    :param user: The user object to update.
    :type user: User
    :param token: The new refresh token string or None.
    :type token: Optional[str]
    :param db: The database session.
    :type db: Session
    """
    user.refresh_token = token
    db.commit()
    db.refresh(user)


def confirm_email(email: str, db: Session) -> None:
    """
    Set a user's email as confirmed.

    :param email: The email address of the user.
    :type email: str
    :param db: The database session.
    :type db: Session
    """
    user = get_user_by_email(email, db)
    if user:
        user.confirmed = True
        db.commit()


def update_avatar(email: str, url: str, db: Session) -> User | None:
    """
    Update a user's avatar URL.

    :param email: The email address of the user.
    :type email: str
    :param url: The new avatar URL.
    :type url: str
    :param db: The database session.
    :type db: Session
    :return: The updated user object if found, otherwise None.
    :rtype: User | None
    """
    user = get_user_by_email(email, db)
    if user:
        user.avatar = url
        db.commit()
    return user
