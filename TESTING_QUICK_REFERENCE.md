# Warbler Testing - Quick Reference Guide

## Setup

### 1. Create Test Database
```bash
createdb warbler-test
```

### 2. Install Dependencies
```bash
pip install flask flask-sqlalchemy flask-wtf flask-bcrypt
```

---

## Running Tests

### Using run_tests.sh Script (Recommended)
```bash
# Make executable (first time only)
chmod +x run_tests.sh

# Run all tests
./run_tests.sh

# Run specific test suite
./run_tests.sh user-model
./run_tests.sh message-model
./run_tests.sh user-views
./run_tests.sh message-views

# Run all model tests
./run_tests.sh models

# Run all view tests
./run_tests.sh views
```

### Using Python Unittest Directly
```bash
# Run all tests in a file
FLASK_ENV=production python -m unittest test_user_model.py

# Run specific test class
FLASK_ENV=production python -m unittest test_user_model.UserModelTestCase

# Run specific test
FLASK_ENV=production python -m unittest test_user_model.UserModelTestCase.test_user_repr

# Run all tests (discover)
FLASK_ENV=production python -m unittest discover

# Verbose output
FLASK_ENV=production python -m unittest test_user_model.py -v
```

---

## Test Files Summary

| File | Tests | What It Tests |
|------|-------|---------------|
| `test_user_model.py` | 16 | User model, auth, relationships |
| `test_message_model.py` | 13 | Message model, likes, constraints |
| `test_user_views.py` | 23 | User routes, sessions, authorization |
| `test_message_views.py` | 15 | Message routes, likes, homepage |
| **TOTAL** | **67** | **Comprehensive coverage** |

---

## Common Test Patterns

### Testing with Session (Logged In)
```python
with self.client as c:
    with c.session_transaction() as sess:
        sess[CURR_USER_KEY] = self.testuser_id
    
    # Make requests as logged-in user
    resp = c.get("/users/profile")
    self.assertEqual(resp.status_code, 200)
```

### Testing Without Session (Logged Out)
```python
with self.client as c:
    # No session set
    resp = c.get("/users/profile", follow_redirects=True)
    self.assertIn("Access unauthorized", str(resp.data))
```

### Testing Form Submission
```python
resp = c.post("/messages/new", data={
    "text": "Hello world"
}, follow_redirects=True)

self.assertEqual(resp.status_code, 200)
```

### Testing Database Changes
```python
# Before
self.assertEqual(len(user.following), 0)

# Action
c.post(f"/users/follow/{other_user_id}")

# After
self.assertEqual(len(user.following), 1)
```

### Testing Validation Errors
```python
from sqlalchemy.exc import IntegrityError

with self.assertRaises(IntegrityError):
    User.signup("duplicate", "test@test.com", "pass", None)
    db.session.commit()
```

---

## Common Assertions

### Status Codes
```python
self.assertEqual(resp.status_code, 200)  # OK
self.assertEqual(resp.status_code, 302)  # Redirect
self.assertEqual(resp.status_code, 404)  # Not Found
```

### Content
```python
self.assertIn("expected text", str(resp.data))
self.assertNotIn("unwanted text", str(resp.data))
```

### Boolean
```python
self.assertTrue(condition)
self.assertFalse(condition)
```

### Equality
```python
self.assertEqual(actual, expected)
self.assertNotEqual(actual, expected)
```

### None
```python
self.assertIsNone(value)
self.assertIsNotNone(value)
```

### Collections
```python
self.assertIn(item, collection)
self.assertNotIn(item, collection)
```

---

## Debugging Failed Tests

### 1. Read the Error Message
```
AssertionError: 'expected' not found in 'actual response data'
```

### 2. Add Print Statements
```python
print(f"Response: {resp.data}")
print(f"Status: {resp.status_code}")
print(f"User count: {len(User.query.all())}")
```

### 3. Check Database State
```python
# After action
users = User.query.all()
for u in users:
    print(f"User: {u.username}, ID: {u.id}")
```

### 4. Run Single Test
```bash
FLASK_ENV=production python -m unittest test_user_model.UserModelTestCase.test_user_repr -v
```

### 5. Use Debugger
```python
import pdb; pdb.set_trace()
```

---

## Troubleshooting

### Database Doesn't Exist
```bash
createdb warbler-test
```

### Debug Toolbar Error
Comment out in app.py:
```python
# toolbar = DebugToolbarExtension(app)
```

### Tests Failing Randomly
Add to tearDown:
```python
def tearDown(self):
    db.session.rollback()
```

### Session Not Working
Use `with self.client as c:` pattern

### IntegrityError
Clean up in setUp:
```python
def setUp(self):
    User.query.delete()
    Message.query.delete()
    db.session.commit()
```

---

## Test Coverage by Feature

### Authentication ✅
- [x] Signup
- [x] Login
- [x] Logout
- [x] Password validation
- [x] Duplicate prevention

### Users ✅
- [x] Profile view
- [x] Profile edit
- [x] User list
- [x] User search
- [x] Delete account

### Following ✅
- [x] Follow user
- [x] Unfollow user
- [x] View following
- [x] View followers
- [x] Authorization checks

### Messages ✅
- [x] Create message
- [x] View message
- [x] Delete message
- [x] Message validation
- [x] Homepage feed

### Likes ✅
- [x] Like message
- [x] Unlike message
- [x] View likes
- [x] Self-like prevention
- [x] Duplicate like prevention

---

## Quick Checklist

Before committing code:

- [ ] All tests pass
- [ ] No print/debug statements
- [ ] Code is formatted
- [ ] New features have tests
- [ ] Test database is clean

---

## Test Statistics

```
Total Tests: 67
├── Model Tests: 29
│   ├── User Model: 16
│   └── Message Model: 13
└── View Tests: 38
    ├── User Views: 23
    └── Message Views: 15
```

---

## Example Test Session

```bash
$ ./run_tests.sh

=== Warbler Test Suite ===

✓ Test database exists

Running User Model Tests...
................
----------------------------------------------------------------------
Ran 16 tests in 0.523s

OK
✓ User Model Tests passed

Running Message Model Tests...
.............
----------------------------------------------------------------------
Ran 13 tests in 0.412s

OK
✓ Message Model Tests passed

Running User Views Tests...
.......................
----------------------------------------------------------------------
Ran 23 tests in 1.234s

OK
✓ User Views Tests passed

Running Message Views Tests...
...............
----------------------------------------------------------------------
Ran 15 tests in 0.876s

OK
✓ Message Views Tests passed

=== Test Summary ===
Passed: 4
All tests passed! 🎉
```

---

## Resources

- [Flask Testing Documentation](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [Python unittest Documentation](https://docs.python.org/3/library/unittest.html)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/14/core/connections.html#testing)

---

## Need Help?

Check the full documentation: `TESTING_DOCUMENTATION.md`