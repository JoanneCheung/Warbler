"""User model tests."""

# run these tests like:
#
#    python -m unittest test_user_model.py


import os
from unittest import TestCase
from sqlalchemy.exc import IntegrityError

from models import db, User, Message, Follows

# BEFORE we import our app, let's set an environmental variable
# to use a different database for tests (we need to do this
# before we import our app, since that will have already
# connected to the database

os.environ['DATABASE_URL'] = "postgresql:///warbler-test"


# Now we can import app

from app import app

# Create our tables (we do this here, so we only create the tables
# once for all tests --- in each test, we'll delete the data
# and create fresh new clean test data

db.create_all()


class UserModelTestCase(TestCase):
    """Test views for users."""

    def setUp(self):
        """Create test client, add sample data."""

        User.query.delete()
        Message.query.delete()
        Follows.query.delete()

        self.client = app.test_client()

    def tearDown(self):
        """Clean up any fouled transactions."""
        db.session.rollback()

    def test_user_model(self):
        """Does basic model work?"""

        u = User(
            email="test@test.com",
            username="testuser",
            password="HASHED_PASSWORD"
        )

        db.session.add(u)
        db.session.commit()

        # User should have no messages & no followers
        self.assertEqual(len(u.messages), 0)
        self.assertEqual(len(u.followers), 0)

    def test_user_repr(self):
        """Does the repr method work as expected?"""

        u = User(
            email="test@test.com",
            username="testuser",
            password="HASHED_PASSWORD"
        )

        db.session.add(u)
        db.session.commit()

        # __repr__ should return string with user id, username, and email
        self.assertIn(f"User #{u.id}", repr(u))
        self.assertIn("testuser", repr(u))
        self.assertIn("test@test.com", repr(u))

    def test_is_following(self):
        """Does is_following successfully detect when user1 is following user2?"""

        u1 = User(
            email="test1@test.com",
            username="testuser1",
            password="HASHED_PASSWORD"
        )

        u2 = User(
            email="test2@test.com",
            username="testuser2",
            password="HASHED_PASSWORD"
        )

        db.session.add_all([u1, u2])
        db.session.commit()

        # u1 follows u2
        u1.following.append(u2)
        db.session.commit()

        # u1 should be following u2
        self.assertTrue(u1.is_following(u2))
        # u2 should NOT be following u1
        self.assertFalse(u2.is_following(u1))

    def test_is_not_following(self):
        """Does is_following successfully detect when user1 is NOT following user2?"""

        u1 = User(
            email="test1@test.com",
            username="testuser1",
            password="HASHED_PASSWORD"
        )

        u2 = User(
            email="test2@test.com",
            username="testuser2",
            password="HASHED_PASSWORD"
        )

        db.session.add_all([u1, u2])
        db.session.commit()

        # No following relationship
        self.assertFalse(u1.is_following(u2))
        self.assertFalse(u2.is_following(u1))

    def test_is_followed_by(self):
        """Does is_followed_by successfully detect when user1 is followed by user2?"""

        u1 = User(
            email="test1@test.com",
            username="testuser1",
            password="HASHED_PASSWORD"
        )

        u2 = User(
            email="test2@test.com",
            username="testuser2",
            password="HASHED_PASSWORD"
        )

        db.session.add_all([u1, u2])
        db.session.commit()

        # u2 follows u1
        u2.following.append(u1)
        db.session.commit()

        # u1 should be followed by u2
        self.assertTrue(u1.is_followed_by(u2))
        # u2 should NOT be followed by u1
        self.assertFalse(u2.is_followed_by(u1))

    def test_is_not_followed_by(self):
        """Does is_followed_by successfully detect when user1 is NOT followed by user2?"""

        u1 = User(
            email="test1@test.com",
            username="testuser1",
            password="HASHED_PASSWORD"
        )

        u2 = User(
            email="test2@test.com",
            username="testuser2",
            password="HASHED_PASSWORD"
        )

        db.session.add_all([u1, u2])
        db.session.commit()

        # No following relationship
        self.assertFalse(u1.is_followed_by(u2))
        self.assertFalse(u2.is_followed_by(u1))

    def test_user_signup_valid(self):
        """Does User.signup successfully create a new user given valid credentials?"""

        u = User.signup(
            username="testuser",
            email="test@test.com",
            password="password",
            image_url=None
        )

        db.session.commit()

        # User should exist in database
        self.assertIsNotNone(u.id)
        self.assertEqual(u.username, "testuser")
        self.assertEqual(u.email, "test@test.com")
        # Password should be hashed (bcrypt hashes start with $2b$)
        self.assertTrue(u.password.startswith("$2b$"))
        self.assertNotEqual(u.password, "password")

    def test_user_signup_duplicate_username(self):
        """Does User.signup fail to create a new user if username is not unique?"""

        u1 = User.signup(
            username="testuser",
            email="test1@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        # Try to create another user with same username
        u2 = User.signup(
            username="testuser",
            email="test2@test.com",
            password="password",
            image_url=None
        )

        # Should raise IntegrityError
        with self.assertRaises(IntegrityError):
            db.session.commit()

    def test_user_signup_duplicate_email(self):
        """Does User.signup fail to create a new user if email is not unique?"""

        u1 = User.signup(
            username="testuser1",
            email="test@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        # Try to create another user with same email
        u2 = User.signup(
            username="testuser2",
            email="test@test.com",
            password="password",
            image_url=None
        )

        # Should raise IntegrityError
        with self.assertRaises(IntegrityError):
            db.session.commit()

    def test_user_signup_invalid_nullable(self):
        """Does User.signup fail if any required fields are None?"""

        # Missing username
        with self.assertRaises(TypeError):
            User.signup(
                username=None,
                email="test@test.com",
                password="password",
                image_url=None
            )

        # Missing email
        with self.assertRaises(TypeError):
            User.signup(
                username="testuser",
                email=None,
                password="password",
                image_url=None
            )

        # Missing password
        with self.assertRaises(ValueError):
            User.signup(
                username="testuser",
                email="test@test.com",
                password=None,
                image_url=None
            )

    def test_user_authenticate_valid(self):
        """Does User.authenticate successfully return a user when given valid username and password?"""

        u = User.signup(
            username="testuser",
            email="test@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        # Authenticate with correct credentials
        authenticated_user = User.authenticate("testuser", "password")

        self.assertIsNotNone(authenticated_user)
        self.assertEqual(authenticated_user.id, u.id)
        self.assertEqual(authenticated_user.username, "testuser")

    def test_user_authenticate_invalid_username(self):
        """Does User.authenticate fail to return a user when the username is invalid?"""

        u = User.signup(
            username="testuser",
            email="test@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        # Try to authenticate with wrong username
        authenticated_user = User.authenticate("wronguser", "password")

        self.assertFalse(authenticated_user)

    def test_user_authenticate_invalid_password(self):
        """Does User.authenticate fail to return a user when the password is invalid?"""

        u = User.signup(
            username="testuser",
            email="test@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        # Try to authenticate with wrong password
        authenticated_user = User.authenticate("testuser", "wrongpassword")

        self.assertFalse(authenticated_user)

    def test_user_likes_relationship(self):
        """Does the likes relationship work correctly?"""

        u = User.signup(
            username="testuser",
            email="test@test.com",
            password="password",
            image_url=None
        )
        db.session.commit()

        m = Message(
            text="Test message",
            user_id=u.id
        )
        db.session.add(m)
        db.session.commit()

        # User should have no likes initially
        self.assertEqual(len(u.likes), 0)

        # Add like
        u.likes.append(m)
        db.session.commit()

        # User should have one like
        self.assertEqual(len(u.likes), 1)
        self.assertEqual(u.likes[0].id, m.id)