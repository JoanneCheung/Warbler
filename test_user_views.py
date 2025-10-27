"""Message View tests."""

# run these tests like:
#
#    FLASK_ENV=production python -m unittest test_message_views.py


import os
from unittest import TestCase

from models import db, connect_db, Message, User

# BEFORE we import our app, let's set an environmental variable
# to use a different database for tests

os.environ['DATABASE_URL'] = "postgresql:///warbler-test"

from app import app, CURR_USER_KEY

# Create our tables (we do this here, so we only create the tables
# once for all tests --- in each test, we'll delete the data
# and create fresh new clean test data

db.create_all()

# Don't have WTForms use CSRF at all, since it's a pain to test

app.config['WTF_CSRF_ENABLED'] = False


class MessageViewTestCase(TestCase):
    """Test views for messages."""

    def setUp(self):
        """Create test client, add sample data."""

        User.query.delete()
        Message.query.delete()

        self.client = app.test_client()

        self.testuser = User.signup(username="testuser",
                                     email="test@test.com",
                                     password="testuser",
                                     image_url=None)
        self.testuser_id = 8989
        self.testuser.id = self.testuser_id

        self.u1 = User.signup("abc", "test1@test.com", "password", None)
        self.u1_id = 778
        self.u1.id = self.u1_id

        db.session.commit()

    def tearDown(self):
        """Clean up fouled transactions."""
        resp = super().tearDown()
        db.session.rollback()
        return resp

    def test_add_message(self):
        """Can you add a message when logged in as yourself?"""

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.post("/messages/new", data={"text": "Hello"}, follow_redirects=True)

            self.assertEqual(resp.status_code, 200)

            # Check message was created
            msg = Message.query.filter_by(text="Hello").first()
            self.assertIsNotNone(msg)
            self.assertEqual(msg.user_id, self.testuser_id)
            self.assertIn("Hello", str(resp.data))

    def test_add_message_no_session(self):
        """When you're logged out, are you prohibited from adding messages?"""

        with self.client as c:
            resp = c.post("/messages/new", data={"text": "Hello"}, follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Access unauthorized", str(resp.data))

            # Check message was NOT created
            msg = Message.query.filter_by(text="Hello").first()
            self.assertIsNone(msg)

    def test_add_message_invalid_user(self):
        """When logged in as one user, are you prohibited from adding a message as another user?"""

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            # Attempt to create message (will be created as testuser, not u1)
            resp = c.post("/messages/new", data={"text": "Trying to impersonate"}, follow_redirects=True)

            self.assertEqual(resp.status_code, 200)

            msg = Message.query.filter_by(text="Trying to impersonate").first()
            self.assertIsNotNone(msg)
            # Message should belong to testuser, not u1
            self.assertEqual(msg.user_id, self.testuser_id)
            self.assertNotEqual(msg.user_id, self.u1_id)

    def test_add_message_logged_out(self):
        """Are you prevented from adding a message when logged out?"""

        with self.client as c:
            resp = c.post("/messages/new", data={"text": "Hello"}, follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Access unauthorized", str(resp.data))

            # Check message was NOT created
            msg = Message.query.filter_by(text="Hello").first()
            self.assertIsNone(msg)

    def test_add_message_invalid(self):
        """Does adding an invalid message fail?"""

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.post("/messages/new", data={"text": ""}, follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("This field is required", str(resp.data))

    def test_show_message(self):
        """Can you view a message?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.testuser_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            m = Message.query.get(1234)

            resp = c.get(f'/messages/{m.id}')

            self.assertEqual(resp.status_code, 200)
            self.assertIn(m.text, str(resp.data))

    def test_delete_message(self):
        """Can you delete your own message when logged in?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.testuser_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.post("/messages/1234/delete", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)

            # Check message was deleted
            m = Message.query.get(1234)
            self.assertIsNone(m)

    def test_delete_message_no_authentication(self):
        """When you're logged out, are you prohibited from deleting messages?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.testuser_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            resp = c.post("/messages/1234/delete", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Access unauthorized", str(resp.data))

            # Check message was NOT deleted
            m = Message.query.get(1234)
            self.assertIsNotNone(m)

    def test_unauthorized_message_delete(self):
        """When logged in as one user, are you prohibited from deleting another user's message?"""

        # Create message from u1
        m = Message(
            id=1234,
            text="u1's message",
            user_id=self.u1_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            # Attempt to delete u1's message while logged in as testuser
            resp = c.post("/messages/1234/delete", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Access unauthorized", str(resp.data))

            # Message should still exist - testuser cannot delete u1's message
            m = Message.query.get(1234)
            self.assertIsNotNone(m)

    def test_like_message(self):
        """Can you like another user's message when logged in?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.u1_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.post("/messages/1234/like", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)

            # Check that message was liked
            self.assertIn(m, self.testuser.likes)

    def test_like_message_logged_out(self):
        """Are you prevented from liking a message when logged out?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.u1_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            resp = c.post("/messages/1234/like", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Access unauthorized", str(resp.data))

    def test_like_own_message(self):
        """Are you prevented from liking your own message?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.testuser_id
        )
        
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.post("/messages/1234/like", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("You cannot like your own messages", str(resp.data))

            # Check that message was NOT liked
            self.assertNotIn(m, self.testuser.likes)

    def test_unlike_message(self):
        """Can you unlike a message when logged in?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.u1_id
        )
        
        db.session.add(m)
        db.session.commit()

        # Like the message first
        self.testuser.likes.append(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.post("/messages/1234/unlike", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)

            # Check that message was unliked
            self.assertNotIn(m, self.testuser.likes)

    def test_unlike_message_logged_out(self):
        """Are you prevented from unliking a message when logged out?"""

        m = Message(
            id=1234,
            text="a test message",
            user_id=self.u1_id
        )
        
        db.session.add(m)
        db.session.commit()

        # Like the message first
        self.testuser.likes.append(m)
        db.session.commit()

        with self.client as c:
            resp = c.post("/messages/1234/unlike", follow_redirects=True)
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Access unauthorized", str(resp.data))

            # Check that message is still liked
            self.assertIn(m, self.testuser.likes)

    def test_homepage_logged_in(self):
        """Does homepage show messages from followed users when logged in?"""

        # Setup following relationship
        self.testuser.following.append(self.u1)
        db.session.commit()

        # Create messages
        m1 = Message(text="Message from u1", user_id=self.u1_id)
        m2 = Message(text="Message from testuser", user_id=self.testuser_id)
        
        db.session.add_all([m1, m2])
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.get("/")
            
            self.assertEqual(resp.status_code, 200)
            
            # Should show messages from followed user and self
            self.assertIn("Message from u1", str(resp.data))
            self.assertIn("Message from testuser", str(resp.data))

    def test_homepage_logged_out(self):
        """Does homepage show landing page when logged out?"""

        with self.client as c:
            resp = c.get("/")
            
            self.assertEqual(resp.status_code, 200)
            self.assertIn("Sign up", str(resp.data))

    def test_homepage_does_not_show_unfollowed(self):
        """Does homepage hide messages from unfollowed users?"""

        # Create user that testuser does NOT follow
        u2 = User.signup("unfollowed", "unfollowed@test.com", "password", None)
        u2.id = 9999
        db.session.commit()

        # Create message from unfollowed user
        m = Message(text="Message from unfollowed", user_id=u2.id)
        db.session.add(m)
        db.session.commit()

        with self.client as c:
            with c.session_transaction() as sess:
                sess[CURR_USER_KEY] = self.testuser_id

            resp = c.get("/")
            
            self.assertEqual(resp.status_code, 200)
            
            # Should NOT show message from unfollowed user
            self.assertNotIn("Message from unfollowed", str(resp.data))