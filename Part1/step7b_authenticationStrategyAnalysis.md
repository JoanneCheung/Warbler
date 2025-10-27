# Warbler Authentication Strategy - Deep Dive

## Overview

This document provides a comprehensive analysis of the authentication strategy used in the Warbler application, explaining how user sessions are managed, how Flask's `g` object is used, and how the application tracks logged-in users.

---

## Table of Contents

1. [How Logged-In Users Are Tracked](#how-logged-in-users-are-tracked)
2. [Flask's `g` Object Explained](#flasks-g-object-explained)
3. [The Purpose of `add_user_to_g()`](#the-purpose-of-add_user_to_g)
4. [Understanding `@app.before_request`](#understanding-appbefore_request)
5. [Complete Authentication Flow](#complete-authentication-flow)
6. [Security Analysis](#security-analysis)

---

## How Logged-In Users Are Tracked

### The Session-Based Approach

Warbler uses **Flask's session** to track logged-in users. Here's how:

### Key Components

#### 1. Session Key Constant

```python
CURR_USER_KEY = "curr_user"
```

**Purpose:** 
- Defines the key name used to store user ID in the session
- Constant ensures consistency across the application
- Makes it easy to change the key name in one place

**Usage:** Acts as a dictionary key for the session object

#### 2. Login Function

```python
def do_login(user):
    """Log in user."""
    session[CURR_USER_KEY] = user.id
```

**What This Does:**
- Stores the user's ID in the Flask session
- Session data is stored in a signed cookie on the client's browser
- Creates: `session["curr_user"] = 5` (for user with ID 5)

**How It Works:**
```
User Login
    ↓
do_login(user) called
    ↓
session["curr_user"] = user.id
    ↓
Flask serializes session data
    ↓
Creates signed cookie
    ↓
Sends cookie to browser
    ↓
Browser stores cookie
    ↓
Browser sends cookie with every request
```

#### 3. Logout Function

```python
def do_logout():
    """Logout user."""
    if CURR_USER_KEY in session:
        del session[CURR_USER_KEY]
```

**What This Does:**
- Removes the user ID from the session
- Effectively logs the user out
- Cookie is updated to not include curr_user

**Process:**
```
User Logout
    ↓
do_logout() called
    ↓
del session["curr_user"]
    ↓
Session data updated
    ↓
Cookie updated
    ↓
User is logged out
```

#### 4. Check If User Is Logged In

Throughout the application:

```python
if CURR_USER_KEY in session:
    # User is logged in
    user_id = session[CURR_USER_KEY]
else:
    # User is not logged in
```

Or more commonly:

```python
if g.user:
    # User is logged in (g.user contains User object)
else:
    # User is not logged in (g.user is None)
```

---

## Flask's `g` Object Explained

### What is `g`?

`g` is a **Flask global object** that provides a namespace for storing data during a single request-response cycle.

### Key Characteristics

| Property | Description |
|----------|-------------|
| **Scope** | Per-request (each HTTP request gets its own `g`) |
| **Lifetime** | Lives only for the duration of one request |
| **Thread-safe** | Each thread/request has its own `g` object |
| **Purpose** | Store data that needs to be accessed by multiple functions during request processing |
| **Reset** | Automatically cleared after the response is sent |

### How `g` Works

```
Request arrives
    ↓
Flask creates new `g` object for this request
    ↓
@app.before_request functions run
    ↓
    ├─ add_user_to_g() sets g.user
    ↓
Route handler executes
    ├─ Can access g.user
    ├─ Can access any other data stored in g
    ↓
Template renders
    ├─ Can access g.user in templates
    ↓
Response sent
    ↓
Flask destroys `g` object
    ↓
Next request gets fresh `g`
```

### Why Use `g`?

**Without `g`:**
```python
@app.route('/users/profile')
def profile():
    # Have to query user from session in every route
    if CURR_USER_KEY in session:
        user = User.query.get(session[CURR_USER_KEY])
    else:
        flash("Access unauthorized.", "danger")
        return redirect("/")
    
    # Use user...
```

**With `g`:**
```python
@app.route('/users/profile')
def profile():
    # g.user is already set by add_user_to_g()
    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")
    
    # Use g.user directly
```

**Benefits:**
1. ✅ **DRY (Don't Repeat Yourself)** - User lookup happens once per request
2. ✅ **Cleaner Code** - Routes don't need to query user from session
3. ✅ **Performance** - User is queried once, not on every route
4. ✅ **Consistency** - All routes access user the same way
5. ✅ **Template Access** - Templates can access `g.user` directly

### Common Misconceptions About `g`

❌ **WRONG:** "`g` persists data across requests"
✅ **CORRECT:** "`g` only exists during a single request"

❌ **WRONG:** "`g` is like session, it stores data on the client"
✅ **CORRECT:** "`g` is server-side and request-scoped"

❌ **WRONG:** "`g` is shared between all users"
✅ **CORRECT:** "Each request has its own `g` object"

---

## The Purpose of `add_user_to_g()`

### Function Definition

```python
@app.before_request
def add_user_to_g():
    """If we're logged in, add curr user to Flask global."""

    if CURR_USER_KEY in session:
        g.user = User.query.get(session[CURR_USER_KEY])
    else:
        g.user = None
```

### Line-by-Line Breakdown

#### Line 1: Decorator

```python
@app.before_request
```

**What It Does:**
- Registers this function to run before every request
- Flask will automatically call this function
- Runs before any route handler executes

#### Line 2-3: Function Declaration & Docstring

```python
def add_user_to_g():
    """If we're logged in, add curr user to Flask global."""
```

**Purpose:** Defines the function and documents its purpose

#### Line 4-5: Check Session

```python
if CURR_USER_KEY in session:
    g.user = User.query.get(session[CURR_USER_KEY])
```

**What Happens:**
1. Checks if `"curr_user"` key exists in session
2. If yes, user is logged in
3. Gets user ID from session: `session["curr_user"]`
4. Queries database for User with that ID
5. Stores User object in `g.user`

**Example:**
```python
# Session contains: {"curr_user": 5}
if "curr_user" in session:  # True
    # session["curr_user"] = 5
    g.user = User.query.get(5)  # Gets User object with ID 5
```

#### Line 6-7: Handle Not Logged In

```python
else:
    g.user = None
```

**What Happens:**
- If no user ID in session, user is not logged in
- Sets `g.user` to `None`
- Routes can check `if not g.user:` to detect logged-out state

### Purpose Summary

The `add_user_to_g()` function serves several critical purposes:

#### 1. **Centralized User Loading**

**Without this function:**
```python
# Every route would need:
@app.route('/some-route')
def some_route():
    if CURR_USER_KEY in session:
        user = User.query.get(session[CURR_USER_KEY])
    else:
        user = None
    # ... rest of route
```

**With this function:**
```python
# Routes just use g.user:
@app.route('/some-route')
def some_route():
    if g.user:
        # User is logged in
    else:
        # User is not logged in
```

#### 2. **Single Database Query Per Request**

```
Request arrives
    ↓
add_user_to_g() runs
    ├─ Queries user once: User.query.get(session[CURR_USER_KEY])
    ↓
Route handler executes
    ├─ Uses g.user (no query)
    ↓
Template renders
    ├─ Uses g.user (no query)
    ↓
Response sent
```

**Performance Benefit:** User is queried once, not multiple times per request.

#### 3. **Template Access**

Templates can access the logged-in user:

```html
{% if g.user %}
  <p>Welcome, {{ g.user.username }}!</p>
  <a href="/users/{{ g.user.id }}">My Profile</a>
{% else %}
  <a href="/signup">Sign Up</a>
  <a href="/login">Log In</a>
{% endif %}
```

#### 4. **Consistent User Access Pattern**

Every route and template accesses the current user the same way:

```python
# In routes
if g.user:
    # Logged in
if not g.user:
    # Not logged in

# Get user info
username = g.user.username
user_id = g.user.id
```

---

## Understanding `@app.before_request`

### What is a "Before Request" Function?

`@app.before_request` is a **Flask decorator** that registers a function to run before every request is processed.

### Request Lifecycle

```
1. Request arrives at Flask
         ↓
2. @app.before_request functions run (in order they were registered)
         ├─ add_user_to_g() runs
         ├─ Other before_request functions (if any)
         ↓
3. Flask matches request to a route
         ↓
4. Route handler executes
         ↓
5. Template renders (if applicable)
         ↓
6. @app.after_request functions run (if any)
         ↓
7. Response sent to client
         ↓
8. @app.teardown_request functions run (if any)
```

### Multiple Before Request Functions

You can have multiple `@app.before_request` functions:

```python
@app.before_request
def first_function():
    """Runs first."""
    print("First!")

@app.before_request
def second_function():
    """Runs second."""
    print("Second!")

@app.before_request
def add_user_to_g():
    """Runs third."""
    if CURR_USER_KEY in session:
        g.user = User.query.get(session[CURR_USER_KEY])
    else:
        g.user = None
```

**Execution Order:**
```
Request
  ↓
first_function()   # Prints "First!"
  ↓
second_function()  # Prints "Second!"
  ↓
add_user_to_g()    # Sets g.user
  ↓
Route handler
```

### When to Use `@app.before_request`

**Good Use Cases:**
- ✅ Load current user (like `add_user_to_g()`)
- ✅ Check authentication/authorization
- ✅ Set up database connections
- ✅ Initialize request-specific data
- ✅ Logging/analytics
- ✅ Check maintenance mode
- ✅ Rate limiting

**Example Use Cases:**

```python
@app.before_request
def check_maintenance_mode():
    """Block all requests if site is in maintenance."""
    if app.config.get('MAINTENANCE_MODE'):
        return render_template('maintenance.html'), 503

@app.before_request
def log_request():
    """Log all incoming requests."""
    print(f"{request.method} {request.path} from {request.remote_addr}")

@app.before_request
def check_banned():
    """Block banned IP addresses."""
    if request.remote_addr in BANNED_IPS:
        abort(403)
```

### Returning Values from Before Request

**Important:** If a before_request function returns a value, Flask treats it as the response and skips the route handler!

```python
@app.before_request
def require_login():
    """Redirect to login if not authenticated."""
    if request.endpoint != 'login' and not g.user:
        return redirect('/login')  # Stops here, route handler doesn't run!
```

**In Warbler's `add_user_to_g()`:**
```python
@app.before_request
def add_user_to_g():
    if CURR_USER_KEY in session:
        g.user = User.query.get(session[CURR_USER_KEY])
    else:
        g.user = None
    # No return statement - continues to route handler
```

**Result:** Function sets `g.user` but doesn't return anything, so request processing continues normally.

---

## Complete Authentication Flow

### Signup Flow

```
1. User visits /signup (GET)
    ↓
2. @app.before_request runs
    ├─ add_user_to_g() runs
    ├─ No session["curr_user"] yet
    ├─ Sets g.user = None
    ↓
3. signup() route handler runs
    ├─ Displays signup form
    ↓
4. User submits form (POST)
    ↓
5. @app.before_request runs again
    ├─ Still g.user = None
    ↓
6. signup() route handler processes form
    ├─ User.signup() creates user
    ├─ db.session.commit() saves to database
    ├─ do_login(user) called
    │   ├─ session["curr_user"] = user.id
    ├─ Redirects to homepage
    ↓
7. Homepage request (GET /)
    ↓
8. @app.before_request runs
    ├─ add_user_to_g() runs
    ├─ "curr_user" IS in session now!
    ├─ g.user = User.query.get(session["curr_user"])
    ├─ g.user is now User object
    ↓
9. homepage() route runs
    ├─ Checks: if g.user: (True!)
    ├─ Shows logged-in homepage
```

### Login Flow

```
1. User visits /login (GET)
    ↓
2. @app.before_request runs
    ├─ g.user = None (not logged in yet)
    ↓
3. login() route displays form
    ↓
4. User submits credentials (POST)
    ↓
5. @app.before_request runs
    ├─ g.user = None (still not logged in)
    ↓
6. login() route processes form
    ├─ User.authenticate() verifies password
    ├─ If valid:
    │   ├─ do_login(user) called
    │   │   ├─ session["curr_user"] = user.id
    │   ├─ Redirect to homepage
    ├─ If invalid:
    │   ├─ Flash error
    │   ├─ Re-display form
    ↓
7. Next request (with session cookie)
    ↓
8. @app.before_request runs
    ├─ "curr_user" in session is True
    ├─ g.user = User.query.get(...)
    ├─ User is now logged in!
```

### Authenticated Request Flow

```
1. Logged-in user visits /users/profile
    ↓
2. Browser sends session cookie
    ├─ Cookie contains: session["curr_user"] = 5
    ↓
3. Flask loads session from cookie
    ↓
4. @app.before_request runs
    ├─ add_user_to_g() runs
    ├─ CURR_USER_KEY in session? Yes!
    ├─ g.user = User.query.get(5)
    ├─ g.user now has User object
    ↓
5. profile() route handler runs
    ├─ Checks: if not g.user:
    ├─ Condition is False (user is logged in)
    ├─ Continues with profile logic
    ├─ Uses g.user.username, g.user.email, etc.
    ↓
6. Template renders
    ├─ Can access {{ g.user.username }}
    ↓
7. Response sent
    ↓
8. g object destroyed (fresh g on next request)
```

### Logout Flow

```
1. Logged-in user clicks logout (POST /logout)
    ↓
2. @app.before_request runs
    ├─ g.user = User object (still logged in)
    ↓
3. logout() route handler runs
    ├─ do_logout() called
    │   ├─ del session["curr_user"]
    │   ├─ Session no longer has user ID
    ├─ Flash success message
    ├─ Redirect to /login
    ↓
4. Browser makes GET /login request
    ├─ Session cookie updated (no curr_user)
    ↓
5. @app.before_request runs
    ├─ add_user_to_g() runs
    ├─ CURR_USER_KEY in session? No!
    ├─ g.user = None
    ↓
6. login() route runs
    ├─ Shows login form with flash message
    ├─ User is logged out
```

---

## Security Analysis

### Session Security

#### Cookie-Based Sessions

**How Flask Session Works:**
```
Session Data (server-side Python dict)
    ↓
Serialized to JSON
    ↓
Signed with SECRET_KEY
    ↓
Base64 encoded
    ↓
Sent as cookie to browser
    ↓
Browser stores cookie
    ↓
Browser sends cookie with every request
    ↓
Flask verifies signature
    ↓
Deserializes to Python dict
```

#### Security Features

**1. Cryptographic Signing**

```python
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', "it's a secret")
```

**Purpose:**
- Flask signs the session cookie with this secret key
- Prevents tampering (user can't modify session data)
- If cookie is modified, signature becomes invalid

**Attack Prevention:**
```
Attacker tries to modify cookie:
  session["curr_user"] = 1  →  session["curr_user"] = 999
                                (try to become admin)
                ↓
Signature becomes invalid
                ↓
Flask rejects cookie
                ↓
Attack fails
```

**2. Session Cookie Properties**

Default Flask session cookies are:
- **HttpOnly** - JavaScript cannot access (prevents XSS attacks)
- **Secure** - Only sent over HTTPS in production
- **SameSite** - CSRF protection

#### Vulnerabilities to Consider

**1. SECRET_KEY Exposure**

⚠️ **Risk:** If SECRET_KEY is exposed, attacker can forge session cookies

**Current Code:**
```python
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', "it's a secret")
```

**Issue:** Default value `"it's a secret"` is weak!

**Mitigation:**
```python
# In production, always use environment variable
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("No SECRET_KEY set for Flask application")
```

**2. Session Hijacking**

⚠️ **Risk:** If attacker steals session cookie, they can impersonate user

**Attack Scenario:**
```
1. User logs in on public WiFi
2. Attacker intercepts session cookie (if not HTTPS)
3. Attacker uses stolen cookie
4. Attacker is now logged in as victim
```

**Mitigation:**
- ✅ Always use HTTPS in production
- ✅ Set `SESSION_COOKIE_SECURE = True` in production
- ✅ Use `SESSION_COOKIE_HTTPONLY = True` (Flask default)
- ✅ Implement session timeout
- ✅ Regenerate session ID on login

**3. Session Fixation**

⚠️ **Risk:** Attacker sets victim's session ID before login

**Mitigation:**
```python
def do_login(user):
    """Log in user."""
    # Regenerate session to prevent session fixation
    session.clear()
    session[CURR_USER_KEY] = user.id
    session.permanent = True  # Optional: make session persistent
```

**4. No Session Timeout**

⚠️ **Risk:** Sessions never expire, remain valid indefinitely

**Current Code:** No timeout implemented

**Mitigation:**
```python
from datetime import timedelta

app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

def do_login(user):
    session[CURR_USER_KEY] = user.id
    session.permanent = True  # Session will expire after PERMANENT_SESSION_LIFETIME
```

### Password Security

The application uses bcrypt for password hashing:

```python
# From models.py
from flask_bcrypt import Bcrypt
bcrypt = Bcrypt()

# Signup
hashed_pwd = bcrypt.generate_password_hash(password).decode('UTF-8')

# Login
is_auth = bcrypt.check_password_hash(user.password, password)
```

**Security Features:**
- ✅ Bcrypt is slow (prevents brute force)
- ✅ Automatic salting
- ✅ Configurable work factor
- ✅ Industry standard

### Authorization Checks

**Pattern Used Throughout:**

```python
@app.route('/some-protected-route')
def protected_route():
    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")
    
    # Protected logic here
```

**Strengths:**
- ✅ Simple and clear
- ✅ Consistent across routes

**Weaknesses:**
- ⚠️ Must remember to add check to every protected route
- ⚠️ Easy to forget

**Better Approach (Decorator):**

```python
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not g.user:
            flash("Access unauthorized.", "danger")
            return redirect("/")
        return f(*args, **kwargs)
    return decorated_function

# Usage
@app.route('/users/profile')
@login_required
def profile():
    # No need to check g.user - decorator handles it
    form = UserEditForm(obj=g.user)
    # ...
```

---

## Comparison with Alternatives

### Flask-Login Extension

**What Warbler Uses:**
- Custom session management
- Manual `g.user` setup
- Manual authorization checks

**Flask-Login Alternative:**

```python
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

login_manager = LoginManager()
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Login
@app.route('/login', methods=['POST'])
def login():
    user = User.authenticate(...)
    if user:
        login_user(user)  # Instead of do_login(user)
        return redirect('/')

# Protected route
@app.route('/profile')
@login_required  # Instead of checking if not g.user
def profile():
    # current_user instead of g.user
    return render_template('profile.html', user=current_user)
```

**Comparison:**

| Feature | Warbler Approach | Flask-Login |
|---------|------------------|-------------|
| Setup | Manual | Extension |
| User Loading | Custom before_request | Built-in user_loader |
| Login | `do_login(user)` | `login_user(user)` |
| Logout | `do_logout()` | `logout_user()` |
| Current User | `g.user` | `current_user` |
| Authorization | Manual checks | `@login_required` decorator |
| Remember Me | Not implemented | Built-in |
| Session Protection | Basic | Enhanced |
| Learning Value | High (understand internals) | Lower (abstracted) |

### JWT (JSON Web Tokens)

**Alternative for APIs:**

```python
# Instead of sessions, use JWT tokens
import jwt

def create_token(user):
    return jwt.encode(
        {'user_id': user.id, 'exp': datetime.utcnow() + timedelta(hours=24)},
        app.config['SECRET_KEY']
    )

@app.route('/api/protected')
def protected():
    token = request.headers.get('Authorization')
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'])
        user_id = payload['user_id']
        # Get user...
    except jwt.InvalidTokenError:
        return jsonify({'error': 'Invalid token'}), 401
```

**When to Use JWT:**
- ✅ API-only applications
- ✅ Mobile apps
- ✅ Microservices
- ✅ Stateless architecture

**When to Use Sessions (like Warbler):**
- ✅ Traditional web applications
- ✅ Server-side rendering
- ✅ Simpler security model
- ✅ Built-in Flask support

---

## Best Practices

### ✅ What Warbler Does Well

1. **Clear Separation of Concerns**
   - `do_login()` - handles login
   - `do_logout()` - handles logout
   - `add_user_to_g()` - handles user loading

2. **Consistent User Access**
   - Always use `g.user` to access current user
   - Never access session directly in routes

3. **DRY Principle**
   - User loading happens once per request
   - Reusable helper functions

4. **Security Basics**
   - Password hashing with bcrypt
   - Session signing with SECRET_KEY

### ⚠️ Areas for Improvement

1. **Add Login Decorator**
   ```python
   def login_required(f):
       @wraps(f)
       def decorated_function(*args, **kwargs):
           if not g.user:
               flash("Access unauthorized.", "danger")
               return redirect("/")
           return f(*args, **kwargs)
       return decorated_function
   ```

2. **Implement Session Timeout**
   ```python
   app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
   ```

3. **Secure Production Config**
   ```python
   if app.config['ENV'] == 'production':
       app.config['SESSION_COOKIE_SECURE'] = True
       app.config['SESSION_COOKIE_HTTPONLY'] = True
       app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
   ```

4. **Regenerate Session on Login**
   ```python
   def do_login(user):
       session.clear()  # Prevent session fixation
       session[CURR_USER_KEY] = user.id
   ```

---

## Summary

### Key Takeaways

1. **Session-Based Authentication**
   - User ID stored in Flask session
   - Session stored as signed cookie
   - Constant `CURR_USER_KEY = "curr_user"` defines session key

2. **Flask's `g` Object**
   - Request-scoped namespace for data
   - Lives only during one request
   - Provides convenient access to current user
   - Automatically cleaned up after response

3. **`add_user_to_g()` Function**
   - Loads user from database using session
   - Sets `g.user` to User object or None
   - Runs before every request via `@app.before_request`
   - Centralizes user loading logic

4. **`@app.before_request` Decorator**
   - Registers functions to run before request processing
   - Used for setup tasks like loading current user
   - Runs before route handlers
   - Multiple before_request functions run in registration order

### Authentication Flow Summary

```
Browser Cookie → Flask Session → add_user_to_g() → g.user → Routes & Templates
```

The system is simple, effective, and educational, showing core Flask authentication concepts without the abstraction of extensions like Flask-Login.

---

## Quick Reference

### Check if User is Logged In

```python
# In routes
if g.user:
    # Logged in
if not g.user:
    # Not logged in

# In templates
{% if g.user %}
  <!-- Logged in content -->
{% endif %}
```

### Login a User

```python
do_login(user)  # Sets session["curr_user"] = user.id
```

### Logout a User

```python
do_logout()  # Removes session["curr_user"]
```

### Get Current User Info

```python
# After add_user_to_g() runs:
username = g.user.username
user_id = g.user.id
email = g.user.email
```

### Protect a Route

```python
@app.route('/protected')
def protected_route():
    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")
    
    # Protected logic
```

---

## Further Reading

- [Flask Documentation - Sessions](https://flask.palletsprojects.com/en/2.3.x/api/#sessions)
- [Flask Documentation - Application Globals (g)](https://flask.palletsprojects.com/en/2.3.x/api/#flask.g)
- [Flask Documentation - Before Request](https://flask.palletsprojects.com/en/2.3.x/api/#flask.Flask.before_request)
- [Flask-Login Documentation](https://flask-login.readthedocs.io/)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)