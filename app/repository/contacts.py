from __future__ import annotations
from datetime import date, timedelta
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.contact import Contact
from app.models.user import User
from app.schemas.contact import ContactCreate, ContactUpdate


def _date_for_month_day(year: int, month: int, day: int) -> date:
    try:
        return date(year, month, day)
    except ValueError:
        return date(year, month, 28)


def get_next_birthday_on_or_after(birthday: date, ref: date) -> date:
    """Next occurrence of birthday's month/day on or after ref (handles Feb 29)."""
    m, d = birthday.month, birthday.day
    for y in (ref.year, ref.year + 1):
        cand = _date_for_month_day(y, m, d)
        if cand >= ref:
            return cand
    return _date_for_month_day(ref.year + 2, m, d)


def get_contacts(
    user: User,
    first_name: Optional[str],
    last_name: Optional[str],
    email: Optional[str],
    skip: int,
    limit: int,
    db: Session,
) -> List[Contact]:
    """
    Retrieve a list of contacts for a specific user with optional filtering.

    :param user: The user requesting their contacts.
    :type user: User
    :param first_name: Optional first name to filter by.
    :type first_name: Optional[str]
    :param last_name: Optional last name to filter by.
    :type last_name: Optional[str]
    :param email: Optional email to filter by.
    :type email: Optional[str]
    :param skip: Number of records to skip.
    :type skip: int
    :param limit: Maximum number of records to return.
    :type limit: int
    :param db: The database session.
    :type db: Session
    :return: A list of contacts matching the criteria.
    :rtype: List[Contact]
    """
    stmt = select(Contact).where(Contact.owner_id == user.id).order_by(Contact.id)
    if first_name is not None and first_name != "":
        stmt = stmt.where(Contact.first_name.ilike(f"%{first_name}%"))
    if last_name is not None and last_name != "":
        stmt = stmt.where(Contact.last_name.ilike(f"%{last_name}%"))
    if email is not None and email != "":
        stmt = stmt.where(Contact.email.ilike(f"%{email}%"))
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def get_contact(contact_id: int, user: User, db: Session) -> Contact | None:
    """
    Retrieve a specific contact by its ID for a given user.

    :param contact_id: The ID of the contact to retrieve.
    :type contact_id: int
    :param user: The user attempting to retrieve the contact.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The contact object if found and belongs to user, otherwise None.
    :rtype: Contact | None
    """
    return db.scalar(
        select(Contact).where(Contact.id == contact_id, Contact.owner_id == user.id)
    )


def create_contact(payload: ContactCreate, user: User, db: Session) -> Contact:
    """
    Create a new contact for a given user.

    :param payload: The contact creation payload.
    :type payload: ContactCreate
    :param user: The user creating the contact.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The newly created contact object.
    :rtype: Contact
    """
    contact = Contact(
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=str(payload.email),
        phone=payload.phone,
        birthday=payload.birthday,
        extra_data=payload.extra_data,
        owner_id=user.id,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def update_contact(
    contact_id: int, payload: ContactUpdate, user: User, db: Session
) -> Contact | None:
    """
    Update an existing contact for a given user.

    :param contact_id: The ID of the contact to update.
    :type contact_id: int
    :param payload: The contact update payload.
    :type payload: ContactUpdate
    :param user: The user attempting to update the contact.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The updated contact object, or None if not found.
    :rtype: Contact | None
    """
    contact = get_contact(contact_id, user, db)
    if contact is None:
        return None

    data = payload.model_dump(exclude_unset=True)
    if "email" in data and data["email"] is not None:
        data["email"] = str(data["email"])
    for key, value in data.items():
        setattr(contact, key, value)

    db.commit()
    db.refresh(contact)
    return contact


def remove_contact(contact_id: int, user: User, db: Session) -> Contact | None:
    """
    Delete an existing contact for a given user.

    :param contact_id: The ID of the contact to delete.
    :type contact_id: int
    :param user: The user attempting to delete the contact.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: The deleted contact object, or None if not found.
    :rtype: Contact | None
    """
    contact = get_contact(contact_id, user, db)
    if contact is None:
        return None
    db.delete(contact)
    db.commit()
    return contact


def get_upcoming_birthdays(user: User, db: Session) -> List[Contact]:
    """
    Retrieve user contacts with upcoming birthdays within the next 7 days.

    :param user: The user requesting their contacts.
    :type user: User
    :param db: The database session.
    :type db: Session
    :return: A list of contacts with upcoming birthdays, sorted by proximity.
    :rtype: List[Contact]
    """
    today = date.today()
    end = today + timedelta(days=7)
    all_contacts = db.scalars(select(Contact).where(Contact.owner_id == user.id)).all()
    result: list[Contact] = []
    for c in all_contacts:
        nxt = get_next_birthday_on_or_after(c.birthday, today)
        if today <= nxt <= end:
            result.append(c)
    result.sort(key=lambda x: get_next_birthday_on_or_after(x.birthday, today))
    return result
