"""Message model tests."""

# run these tests like:
#
#    python -m unittest test_message_model.py


import os
from unittest import TestCase
from datetime import datetime

from models import db, User, Message, Likes

# BEFORE we import our app, let's set an environmental variable
# to use a different database for tests

os.environ['DATABASE_URL'] = "postgresql:///warbler-test"

from app import app

db.create_all()


class MessageModelTestCase(TestCase):
    """Test Message model."""

    def setUp(self):
        """Create test client, add sample data."""

        User.query.delete()
        Message.query.delete()
        Likes.query.delete()

        self.client = app.test_client()

        # Create test user
        self.user = User.signup(
            username="testuser",
            email="test@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

    def tearDown(self):
        """Clean up any fouled transactions."""
        db.session.rollback()

    def test_message_model(self):
        """Does basic model work?"""

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # Message should exist
        self.assertIsNotNone(m.id)
        self.assertEqual(m.text, "Test message")
        self.assertEqual(m.user_id, self.user.id)

    def test_message_timestamp(self):
        """Does message have a timestamp?"""

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # Message should have timestamp
        self.assertIsNotNone(m.timestamp)
        self.assertIsInstance(m.timestamp, datetime)

    def test_message_user_relationship(self):
        """Does the message have correct user relationship?"""

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # Message should belong to user
        self.assertEqual(m.user.id, self.user.id)
        self.assertEqual(m.user.username, "testuser")

        # User should have this message
        self.assertEqual(len(self.user.messages), 1)
        self.assertEqual(self.user.messages[0].id, m.id)

    def test_message_text_required(self):
        """Does creating a message without text fail?"""

        m = Message(
            text=None,
            user_id=self.user.id
        )

        db.session.add(m)

        # Should raise error when committing
        with self.assertRaises(Exception):
            db.session.commit()

    def test_message_user_id_required(self):
        """Does creating a message without user_id fail?"""

        m = Message(
            text="Test message",
            user_id=None
        )

        db.session.add(m)

        # Should raise error when committing
        with self.assertRaises(Exception):
            db.session.commit()

    def test_message_text_max_length(self):
        """Does message respect 140 character limit?"""

        # Create message with exactly 140 characters
        m = Message(
            text="a" * 140,
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        self.assertEqual(len(m.text), 140)

        # Create message with 141 characters (over limit)
        m2 = Message(
            text="a" * 141,
            user_id=self.user.id
        )

        db.session.add(m2)

        # Should raise error due to length constraint
        with self.assertRaises(Exception):
            db.session.commit()

    def test_message_cascade_delete_user(self):
        """Does deleting a user delete their messages?"""

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        message_id = m.id

        # Delete user
        db.session.delete(self.user)
        db.session.commit()

        # Message should also be deleted
        deleted_message = Message.query.get(message_id)
        self.assertIsNone(deleted_message)

    def test_message_likes(self):
        """Can a message be liked?"""

        u2 = User.signup(
            username="testuser2",
            email="test2@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # User2 likes the message
        u2.likes.append(m)
        db.session.commit()

        # Check likes
        self.assertEqual(len(u2.likes), 1)
        self.assertEqual(u2.likes[0].id, m.id)

    def test_message_multiple_likes(self):
        """Can multiple users like the same message?"""

        u2 = User.signup(
            username="testuser2",
            email="test2@test.com",
            password="password",
            image_url=None
        )

        u3 = User.signup(
            username="testuser3",
            email="test3@test.com",
            password="password",
            image_url=None
        )

        db.session.commit()

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # Multiple users like the same message
        u2.likes.append(m)
        u3.likes.append(m)
        db.session.commit()

        # Check that both users have liked the message
        self.assertIn(m, u2.likes)
        self.assertIn(m, u3.likes)
        self.assertEqual(len(u2.likes), 1)
        self.assertEqual(len(u3.likes), 1)

    def test_message_duplicate_like_prevented(self):
        """Does the database prevent a user from liking the same message twice?"""

        u2 = User.signup(
            username="testuser2",
            email="test2@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # User2 likes the message
        u2.likes.append(m)
        db.session.commit()

        # Try to like again
        u2.likes.append(m)

        # Should raise IntegrityError due to unique constraint
        with self.assertRaises(Exception):
            db.session.commit()

    def test_message_unlike(self):
        """Can a user unlike a message?"""

        u2 = User.signup(
            username="testuser2",
            email="test2@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # User2 likes the message
        u2.likes.append(m)
        db.session.commit()

        self.assertEqual(len(u2.likes), 1)

        # User2 unlikes the message
        u2.likes.remove(m)
        db.session.commit()

        self.assertEqual(len(u2.likes), 0)

    def test_message_cascade_delete_with_likes(self):
        """Does deleting a message delete associated likes?"""

        u2 = User.signup(
            username="testuser2",
            email="test2@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        m = Message(
            text="Test message",
            user_id=self.user.id
        )

        db.session.add(m)
        db.session.commit()

        # User2 likes the message
        u2.likes.append(m)
        db.session.commit()

        self.assertEqual(len(u2.likes), 1)

        # Delete message
        db.session.delete(m)
        db.session.commit()

        # Like should be deleted (cascade)
        self.assertEqual(len(u2.likes), 0)