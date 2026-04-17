import unittest
from unittest.mock import MagicMock

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate
from app.repository.users import (
    get_user_by_email,
    create_user,
    update_token,
    confirm_email,
    update_avatar
)

class TestUsersRepository(unittest.TestCase):
    def setUp(self):
        self.session = MagicMock(spec=Session)

    def test_get_user_by_email(self):
        user = User(email="test@test.com")
        self.session.scalar.return_value = user

        result = get_user_by_email("test@test.com", self.session)
        self.assertEqual(result, user)
        self.session.scalar.assert_called_once()

    def test_create_user(self):
        user_data = UserCreate(username="testuser", email="t@test.com", password="password")
        result = create_user(user_data, "hashed", self.session)

        self.assertEqual(result.username, user_data.username)
        self.assertEqual(result.email, user_data.email)
        self.assertEqual(result.hashed_password, "hashed")

    def test_update_token(self):
        user = User(email="test@test.com", refresh_token="old")
        update_token(user, "new_token", self.session)

        self.assertEqual(user.refresh_token, "new_token")
        self.session.commit.assert_called_once()

    def test_confirm_email(self):
        user = User(email="test@test.com", confirmed=False)
        self.session.scalar.return_value = user

        confirm_email("test@test.com", self.session)
        self.assertTrue(user.confirmed)
        self.session.commit.assert_called_once()

    def test_update_avatar(self):
        user = User(email="test@test.com", avatar="old")
        self.session.scalar.return_value = user
        
        result = update_avatar("test@test.com", "new_avatar", self.session)
        
        self.assertEqual(result.avatar, "new_avatar")
        self.session.commit.assert_called_once()
