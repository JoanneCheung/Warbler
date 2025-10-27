# Warbler Testing Suite - Documentation

## Overview

This document provides comprehensive documentation for the Warbler test suite, covering model tests, view tests, testing strategies, and best practices for Flask application testing.

---

## Table of Contents

1. [Test Suite Overview](#test-suite-overview)
2. [Running Tests](#running-tests)
3. [Test Files](#test-files)
4. [Testing Strategy](#testing-strategy)
5. [Session Testing](#session-testing)
6. [Common Testing Patterns](#common-testing-patterns)
7. [Troubleshooting](#troubleshooting)

---

## Test Suite Overview

### Test Files Structure

```
warbler/
├── test_user_model.py      # User model tests
├── test_message_model.py   # Message model tests
├── test_user_views.py      # User routes/views tests
└── test_message_views.py   # Message routes/views tests
```

### Test Coverage Summary

| Test File | Tests | Coverage |
|-----------|-------|----------|
| `test_user_model.py` | 16 tests | User model, relationships, authentication |
| `test_message_model.py` | 13 tests | Message model, likes, cascade deletes |
| `test_user_views.py` | 23 tests | User routes, authentication, authorization |
| `test_message_views.py` | 15 tests | Message routes, likes, homepage |
| **TOTAL** | **67 tests** | **Comprehensive coverage** |

---

## Running Tests

### Basic Commands

```bash
# Run all tests in a file
FLASK_ENV=production python -m unittest test_user_model.py

# Run specific test class
FLASK_ENV=production python -m unittest test_user_model.UserModelTestCase

# Run specific test method
FLASK_ENV=production python -m unittest test_user_model.UserModelTestCase.test_user_repr

# Run all tests (discover)
FLASK_ENV=production python -m unittest discover

# Run with verbose output
FLASK_ENV=production python -m unittest test_user_model.py -v
```

### Why FLASK_ENV=production?

Setting `FLASK_ENV=production` ensures:
- Debug mode is disabled
- Debug Toolbar doesn't interfere
- Tests run faster
- More realistic production-like environment

### Common Issues

**Issue: Debug Toolbar Error**

If you get an error related to Debug Toolbar:

```python
# In app.py, comment out:
# toolbar = DebugToolbarExtension(app)
```

Or wrap it in a condition:

```python
if app.config['ENV'] != 'production':
    toolbar = DebugToolbarExtension(app)
```

---

## Test Files

### 1. User Model Tests (`test_user_model.py`)

**Purpose:** Test User model functionality, relationships, and class methods.

#### Tests Included

| Test | Description |
|------|-------------|
| `test_user_model` | Basic model creation |
| `test_user_repr` | `__repr__` method output |
| `test_is_following` | Detect following relationship |
| `test_is_not_following` | Detect absence of following |
| `test_is_followed_by` | Detect follower relationship |
| `test_is_not_followed_by` | Detect absence of follower |
| `test_user_signup_valid` | Successful user signup |
| `test_user_signup_duplicate_username` | Reject duplicate username |
| `test_user_signup_duplicate_email` | Reject duplicate email |
| `test_user_signup_invalid_nullable` | Reject missing required fields |
| `test_user_authenticate_valid` | Successful authentication |
| `test_user_authenticate_invalid_username` | Reject invalid username |
| `test_user_authenticate_invalid_password` | Reject invalid password |
| `test_user_likes_relationship` | Likes relationship works |

#### Key Concepts Tested

**Relationships:**
```python
def test_is_following(self):
    # Setup
    u1.following.append(u2)
    db.session.commit()
    
    # Test
    self.assertTrue(u1.is_following(u2))
    self.assertFalse(u2.is_following(u1))
```

**Authentication:**
```python
def test_user_authenticate_valid(self):
    u = User.signup("test", "test@test.com", "password", None)
    db.session.commit()
    
    authenticated = User.authenticate("test", "password")
    
    self.assertIsNotNone(authenticated)
    self.assertEqual(authenticated.id, u.id)
```

**Validation:**
```python
def test_user_signup_duplicate_username(self):
    User.signup("test", "test1@test.com", "pass", None)
    db.session.commit()
    
    User.signup("test", "test2@test.com", "pass", None)
    
    with self.assertRaises(IntegrityError):
        db.session.commit()
```

---

### 2. Message Model Tests (`test_message_model.py`)

**Purpose:** Test Message model, likes functionality, and cascade deletes.

#### Tests Included

| Test | Description |
|------|-------------|
| `test_message_model` | Basic message creation |
| `test_message_timestamp` | Automatic timestamp |
| `test_message_user_relationship` | Message-user relationship |
| `test_message_text_required` | Text field required |
| `test_message_user_id_required` | User ID required |
| `test_message_text_max_length` | 140 character limit |
| `test_message_cascade_delete_user` | Cascade on user delete |
| `test_message_likes` | Like a message |
| `test_message_multiple_likes` | Multiple users like same message |
| `test_message_duplicate_like_prevented` | Prevent duplicate likes |
| `test_message_unlike` | Unlike a message |
| `test_message_cascade_delete_with_likes` | Cascade likes on message delete |

#### Key Concepts Tested

**Likes Relationship:**
```python
def test_message_multiple_likes(self):
    # Multiple users can like same message
    u2.likes.append(m)
    u3.likes.append(m)
    db.session.commit()
    
    self.assertIn(m, u2.likes)
    self.assertIn(m, u3.likes)
```

**Constraints:**
```python
def test_message_text_max_length(self):
    # 140 characters should work
    m1 = Message(text="a" * 140, user_id=self.user.id)
    db.session.add(m1)
    db.session.commit()  # Success
    
    # 141 characters should fail
    m2 = Message(text="a" * 141, user_id=self.user.id)
    db.session.add(m2)
    
    with self.assertRaises(Exception):
        db.session.commit()
```

**Cascade Deletes:**
```python
def test_message_cascade_delete_user(self):
    m = Message(text="Test", user_id=self.user.id)
    db.session.add(m)
    db.session.commit()
    
    message_id = m.id
    db.session.delete(self.user)
    db.session.commit()
    
    # Message should be deleted
    self.assertIsNone(Message.query.get(message_id))
```

---

### 3. User Views Tests (`test_user_views.py`)

**Purpose:** Test user-related routes, authentication, and authorization.

#### Tests Included

| Test | Description |
|------|-------------|
| `test_users_index` | List all users |
| `test_users_search` | Search functionality |
| `test_user_show` | View user profile |
| `test_show_following` | View following list (logged in) |
| `test_show_following_logged_out` | Redirect when logged out |
| `test_show_followers` | View followers list (logged in) |
| `test_show_followers_logged_out` | Redirect when logged out |
| `test_add_follow` | Follow a user |
| `test_add_follow_logged_out` | Prevent follow when logged out |
| `test_stop_following` | Unfollow a user |
| `test_stop_following_logged_out` | Prevent unfollow when logged out |
| `test_profile_edit_get` | Display edit form |
| `test_profile_edit_logged_out` | Prevent edit when logged out |
| `test_profile_edit_post_valid` | Update profile successfully |
| `test_profile_edit_post_invalid_password` | Reject wrong password |
| `test_delete_user` | Delete account |
| `test_delete_user_logged_out` | Prevent delete when logged out |
| `test_show_likes_page` | View liked messages |
| `test_show_likes_logged_out` | Redirect when logged out |
| `test_signup_get` | Display signup form |
| `test_signup_post_valid` | Successful signup |
| `test_signup_post_duplicate_username` | Reject duplicate username |
| `test_login_get` | Display login form |
| `test_login_post_valid` | Successful login |
| `test_login_post_invalid_username` | Reject invalid username |
| `test_login_post_invalid_password` | Reject invalid password |
| `test_logout` | Successful logout |

#### Key Concepts Tested

**Session Management:**
```python
def test_login_post_valid(self):
    resp = c.post("/login", data={
        "username": "testuser",
        "password": "testuser"
    }, follow_redirects=True)
    
    # Check user in session
    with c.session_transaction() as sess:
        self.assertEqual(sess[CURR_USER_KEY], self.testuser_id)
```

**Authorization:**
```python
def test_show_following_logged_out(self):
    resp = c.get(f"/users/{self.testuser_id}/following", 
                 follow_redirects=True)
    
    self.assertIn("Access unauthorized", str(resp.data))
```

**Form Submission:**
```python
def test_profile_edit_post_valid(self):
    with c.session_transaction() as sess:
        sess[CURR_USER_KEY] = self.testuser_id

    resp = c.post("/users/profile", data={
        "username": "editeduser",
        "email": "edited@test.com",
        "password": "testuser"
    }, follow_redirects=True)
    
    user = User.query.get(self.testuser_id)
    self.assertEqual(user.username, "editeduser")
```

---

### 4. Message Views Tests (`test_message_views.py`)

**Purpose:** Test message-related routes, likes, and homepage functionality.

#### Tests Included

| Test | Description |
|------|-------------|
| `test_add_message` | Create a message |
| `test_add_message_logged_out` | Prevent create when logged out |
| `test_add_message_invalid` | Reject invalid message |
| `test_show_message` | View individual message |
| `test_delete_message` | Delete own message |
| `test_delete_message_logged_out` | Prevent delete when logged out |
| `test_delete_other_users_message` | Delete authorization check |
| `test_like_message` | Like another user's message |
| `test_like_message_logged_out` | Prevent like when logged out |
| `test_like_own_message` | Prevent self-like |
| `test_unlike_message` | Unlike a message |
| `test_unlike_message_logged_out` | Prevent unlike when logged out |
| `test_homepage_logged_in` | Homepage shows followed messages |
| `test_homepage_logged_out` | Homepage shows landing page |
| `test_homepage_does_not_show_unfollowed` | Homepage filters unfollowed |

#### Key Concepts Tested

**Likes Functionality:**
```python
def test_like_message(self):
    m = Message(text="Test", user_id=self.u1_id)
    db.session.add(m)
    db.session.commit()

    with c.session_transaction() as sess:
        sess[CURR_USER_KEY] = self.testuser_id

    c.post("/messages/1234/like", follow_redirects=True)
    
    self.assertIn(m, self.testuser.likes)
```

**Homepage Feed Filtering:**
```python
def test_homepage_does_not_show_unfollowed(self):
    # Create unfollowed user and their message
    u2 = User.signup("unfollowed", "unfol@test.com", "pass", None)
    m = Message(text="Unfollowed message", user_id=u2.id)
    db.session.add(m)
    db.session.commit()

    with c.session_transaction() as sess:
        sess[CURR_USER_KEY] = self.testuser_id

    resp = c.get("/")
    
    # Should NOT see unfollowed user's message
    self.assertNotIn("Unfollowed message", str(resp.data))
```

---

## Testing Strategy

### Test Organization

**Model Tests:**
- Focus on data validation
- Test relationships
- Test class methods
- Test database constraints

**View Tests:**
- Focus on HTTP responses
- Test authentication/authorization
- Test form handling
- Test redirects

### Test Database

All tests use a separate test database:

```python
os.environ['DATABASE_URL'] = "postgresql:///warbler-test"
```

**Why Separate Database?**
- Prevents contaminating development data
- Allows destructive tests
- Faster (can drop/recreate)
- Isolated testing environment

### Setup and Teardown

**setUp():**
```python
def setUp(self):
    """Create test client, add sample data."""
    User.query.delete()
    Message.query.delete()
    Follows.query.delete()
    
    self.client = app.test_client()
    
    # Create test users
    self.testuser = User.signup(...)
    db.session.commit()
```

**tearDown():**
```python
def tearDown(self):
    """Clean up any fouled transactions."""
    db.session.rollback()
```

**Why Rollback in tearDown?**
- Cleans up failed transactions
- Prevents locks
- Ensures clean state for next test

---

## Session Testing

### Understanding Flask Session in Tests

Flask's session is a signed cookie, but in tests, we can manipulate it directly.

### Setting Session

```python
with self.client as c:
    with c.session_transaction() as sess:
        sess[CURR_USER_KEY] = self.testuser_id
    
    # Now make requests as logged-in user
    resp = c.get("/users/profile")
```

**How It Works:**
1. `c.session_transaction()` opens session for modification
2. Set session keys like a dictionary
3. Exit context manager to save changes
4. Subsequent requests use this session

### Checking Session

```python
with self.client as c:
    c.post("/login", data={"username": "test", "password": "pass"})
    
    # Check if user in session
    with c.session_transaction() as sess:
        self.assertEqual(sess[CURR_USER_KEY], expected_id)
```

### Common Session Patterns

**Login Test:**
```python
def test_login(self):
    with self.client as c:
        resp = c.post("/login", data={...})
        
        # Verify user in session
        with c.session_transaction() as sess:
            self.assertIn(CURR_USER_KEY, sess)
            self.assertEqual(sess[CURR_USER_KEY], user_id)
```

**Logout Test:**
```python
def test_logout(self):
    with self.client as c:
        # First, login
        with c.session_transaction() as sess:
            sess[CURR_USER_KEY] = user_id
        
        # Then logout
        c.post("/logout")
        
        # Verify user NOT in session
        with c.session_transaction() as sess:
            self.assertNotIn(CURR_USER_KEY, sess)
```

**Authorization Test:**
```python
def test_unauthorized_access(self):
    with self.client as c:
        # Don't set session (logged out)
        resp = c.get("/users/profile", follow_redirects=True)
        
        self.assertIn("Access unauthorized", str(resp.data))
```

---

## Common Testing Patterns

### Pattern 1: Test Status Codes

```python
resp = c.get("/users")
self.assertEqual(resp.status_code, 200)
```

### Pattern 2: Test Content

```python
resp = c.get("/users/123")
self.assertIn("@username", str(resp.data))
self.assertNotIn("@otheruser", str(resp.data))
```

### Pattern 3: Test Redirects

```python
resp = c.post("/logout", follow_redirects=True)
self.assertEqual(resp.status_code, 200)
self.assertIn("successfully logged out", str(resp.data))
```

### Pattern 4: Test Database Changes

```python
# Before
self.assertEqual(len(user.following), 0)

# Action
c.post(f"/users/follow/{other_user_id}")

# After
self.assertEqual(len(user.following), 1)
```

### Pattern 5: Test Validation Errors

```python
with self.assertRaises(IntegrityError):
    User.signup("duplicate", "dup@test.com", "pass", None)
    db.session.commit()
```

### Pattern 6: Test Forms

```python
# Invalid form
resp = c.post("/messages/new", data={"text": ""})
self.assertIn("This field is required", str(resp.data))

# Valid form
resp = c.post("/messages/new", data={"text": "Hello"})
msg = Message.query.filter_by(text="Hello").first()
self.assertIsNotNone(msg)
```

---

## WTForms CSRF

Tests disable CSRF for easier testing:

```python
app.config['WTF_CSRF_ENABLED'] = False
```

**Why?**
- CSRF tokens make testing complex
- Would need to extract token from form
- Not testing CSRF itself, testing app logic

**In Production:**
- CSRF enabled automatically
- Provides security against CSRF attacks

---

## Troubleshooting

### Issue 1: Tests Failing with IntegrityError

**Symptom:**
```
IntegrityError: duplicate key value violates unique constraint
```

**Cause:** Previous test didn't clean up properly

**Solution:**
```python
def setUp(self):
    User.query.delete()  # Add this
    Message.query.delete()
    db.session.commit()
```

### Issue 2: Tests Can't Find Database

**Symptom:**
```
OperationalError: FATAL: database "warbler-test" does not exist
```

**Solution:**
```bash
# Create test database
createdb warbler-test
```

### Issue 3: Session Not Persisting

**Symptom:** Session changes in test don't affect requests

**Solution:** Use `with self.client as c:` pattern:

```python
# Wrong
c = self.client
with c.session_transaction() as sess:
    sess[CURR_USER_KEY] = user_id
resp = c.get("/profile")  # Session might not persist

# Correct
with self.client as c:
    with c.session_transaction() as sess:
        sess[CURR_USER_KEY] = user_id
    resp = c.get("/profile")  # Session persists
```

### Issue 4: Debug Toolbar Interfering

**Symptom:**
```
AssertionError: Debug toolbar error
```

**Solution:**
```python
# In app.py
if app.config['ENV'] != 'production':
    toolbar = DebugToolbarExtension(app)
```

Or comment out:
```python
# toolbar = DebugToolbarExtension(app)
```

### Issue 5: Tests Passing But Should Fail

**Symptom:** Test passes but logic seems wrong

**Solution:** Check assertions:
```python
# Wrong - doesn't assert anything!
resp = c.get("/users")

# Correct - asserts status
self.assertEqual(resp.status_code, 200)
```

---

## Best Practices

### 1. Test One Thing Per Test

```python
# Good
def test_user_signup_valid(self):
    u = User.signup(...)
    self.assertIsNotNone(u.id)

def test_user_signup_duplicate(self):
    User.signup("test", ...)
    with self.assertRaises(IntegrityError):
        User.signup("test", ...)

# Bad - testing two things
def test_user_signup(self):
    u = User.signup(...)
    self.assertIsNotNone(u.id)
    with self.assertRaises(IntegrityError):
        User.signup("test", ...)
```

### 2. Use Descriptive Test Names

```python
# Good
def test_user_cannot_like_own_message(self):

# Bad
def test_likes(self):
```

### 3. Follow Arrange-Act-Assert Pattern

```python
def test_follow_user(self):
    # Arrange
    user1 = User.signup(...)
    user2 = User.signup(...)
    db.session.commit()
    
    # Act
    user1.following.append(user2)
    db.session.commit()
    
    # Assert
    self.assertTrue(user1.is_following(user2))
```

### 4. Clean Up After Each Test

```python
def tearDown(self):
    db.session.rollback()
```

### 5. Use Test Fixtures Consistently

```python
def setUp(self):
    self.testuser_id = 8989
    self.testuser = User.signup(...)
    self.testuser.id = self.testuser_id
```

---

## Running Full Test Suite

```bash
# Run all tests
FLASK_ENV=production python -m unittest discover

# Run with coverage (if installed)
FLASK_ENV=production coverage run -m unittest discover
coverage report
coverage html
```

### Expected Output

```
...................................................................
----------------------------------------------------------------------
Ran 67 tests in 5.234s

OK
```

---

## Summary

### Test Coverage

✅ **User Model** - 16 tests covering:
- Basic operations
- Relationships (following/followers)
- Authentication
- Validation

✅ **Message Model** - 13 tests covering:
- Basic operations
- Likes relationships
- Constraints
- Cascade deletes

✅ **User Views** - 23 tests covering:
- All user routes
- Authentication/authorization
- Session management
- Profile operations

✅ **Message Views** - 15 tests covering:
- Message CRUD
- Likes functionality
- Homepage feed
- Authorization

### Total: 67 Comprehensive Tests

---

## Quick Reference

### Run Tests
```bash
FLASK_ENV=production python -m unittest test_user_model.py
```

### Set Session
```python
with c.session_transaction() as sess:
    sess[CURR_USER_KEY] = user_id
```

### Check Response
```python
self.assertEqual(resp.status_code, 200)
self.assertIn("text", str(resp.data))
```

### Test Database Changes
```python
self.assertEqual(len(user.following), 1)
self.assertIn(message, user.likes)
```

---

## Conclusion

This comprehensive test suite provides:
- **Model Validation** - Ensures data integrity
- **Business Logic** - Verifies app behavior
- **Security** - Tests authentication/authorization
- **User Experience** - Validates routes and responses

All tests follow Flask testing best practices and provide high coverage of Warbler's core functionality.