import unittest
from unittest.mock import MagicMock
from datetime import date

from sqlalchemy.orm import Session

from app.models.contact import Contact
from app.models.user import User
from app.schemas.contact import ContactCreate, ContactUpdate
from app.repository.contacts import (
    get_contacts,
    get_contact,
    create_contact,
    update_contact,
    remove_contact,
)

class TestContactsRepository(unittest.TestCase):

    def setUp(self):
        self.session = MagicMock(spec=Session)
        self.user = User(id=1, email="test@test.com")
        
    def test_get_contacts(self):
        contacts = [Contact(id=1), Contact(id=2)]
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = contacts
        self.session.scalars.return_value = mock_scalars

        result = get_contacts(self.user, None, None, None, 0, 10, self.session)

        self.assertEqual(result, contacts)

    def test_get_contact(self):
        contact = Contact(id=1)
        self.session.scalar.return_value = contact

        result = get_contact(1, self.user, self.session)
        self.assertEqual(result, contact)

    def test_create_contact(self):
        contact_data = ContactCreate(
            first_name="John", 
            last_name="Doe", 
            email="jd@test.com", 
            phone="1234567890", 
            birthday=date(1990, 1, 1),
            extra_data=""
        )
        result = create_contact(contact_data, self.user, self.session)

        self.assertEqual(result.first_name, contact_data.first_name)
        self.assertTrue(hasattr(result, "id"))

    def test_update_contact(self):
        contact_data = ContactUpdate(first_name="NewName")
        contact = Contact(id=1, first_name="OldName")
        
        self.session.scalar.return_value = contact

        result = update_contact(1, contact_data, self.user, self.session)

        self.assertEqual(result.first_name, "NewName")

    def test_remove_contact(self):
        contact = Contact(id=1)
        self.session.scalar.return_value = contact
        
        result = remove_contact(1, self.user, self.session)
        self.session.delete.assert_called_once_with(contact)
        self.session.commit.assert_called_once()
        self.assertEqual(result, contact)
