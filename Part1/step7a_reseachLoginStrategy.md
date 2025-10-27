### **Step Seven: Research and Understand Login Strategy**

Look over the code in ***app.py*** related to authentication.

- How is the logged in user being kept track of?
- What is Flask’s ***g*** object?
- What is the purpose of ***add_user_to_g ?***
- What does ***@app.before_request*** mean?

Quick Answers to Your Questions
1. How is the logged-in user being kept track of?
Answer: Using Flask's session (a signed cookie stored in the browser).
pythonCURR_USER_KEY = "curr_user"

# On login:
session[CURR_USER_KEY] = user.id  # Stores user ID in session

# On logout:
del session[CURR_USER_KEY]  # Removes user ID from session
The user's ID is stored in session["curr_user"], which Flask serializes into a signed cookie sent to the browser.

2. What is Flask's g object?
Answer: g is a request-scoped global namespace for storing data during a single request.
Key Properties:

✅ Lives only during ONE request
✅ Fresh g object for each request
✅ Destroyed after response is sent
✅ Thread-safe (each request has its own g)
✅ Can store any data you want

Think of it like:
python# Pseudo-code of what Flask does:
def handle_request():
    g = {}  # Create fresh g for this request
    
    # Before request functions
    add_user_to_g()  # Sets g.user
    
    # Route handler
    route_handler()  # Can access g.user
    
    # Template rendering
    render_template()  # Can access g.user
    
    # Send response
    send_response()
    
    # g is destroyed here

3. What is the purpose of add_user_to_g()?
Answer: To load the current user from the database and make it available throughout the request via g.user.
python@app.before_request
def add_user_to_g():
    """If we're logged in, add curr user to Flask global."""
    
    if CURR_USER_KEY in session:
        # User is logged in - load their data
        g.user = User.query.get(session[CURR_USER_KEY])
    else:
        # User is not logged in
        g.user = None
```

**What it does:**
1. Checks if user ID exists in session
2. If yes, queries database for User object
3. Stores User object in `g.user` (or `None` if not logged in)
4. Now all routes and templates can access `g.user`

**Benefits:**
- ✅ Centralized user loading (DRY)
- ✅ One database query per request (not multiple)
- ✅ Clean access: `g.user.username` instead of complex session/query logic
- ✅ Templates can use `{{ g.user.username }}`

---

### 4. **What does `@app.before_request` mean?**

**Answer:** It's a **decorator** that registers a function to run **before every request** is processed.

**Request Lifecycle:**
```
1. Request arrives
         ↓
2. @app.before_request functions run
         ├─ add_user_to_g() runs  ← Sets g.user
         ↓
3. Route handler executes
         ├─ Can use g.user
         ↓
4. Template renders
         ├─ Can use {{ g.user }}
         ↓
5. Response sent
         ↓
6. g is destroyed
Example:
python@app.before_request
def add_user_to_g():
    # This runs BEFORE every route handler
    if CURR_USER_KEY in session:
        g.user = User.query.get(session[CURR_USER_KEY])
    else:
        g.user = None

@app.route('/')
def homepage():
    # g.user is already set by add_user_to_g()
    if g.user:
        return f"Hello {g.user.username}!"
    else:
        return "Hello stranger!"
```

---

## Visual Summary
```
┌─────────────────────────────────────────────────────┐
│                   USER LOGS IN                      │
└─────────────────────────────────────────────────────┘
                        ↓
         session["curr_user"] = user.id
                        ↓
              (Stored in signed cookie)
                        ↓
┌─────────────────────────────────────────────────────┐
│              SUBSEQUENT REQUEST ARRIVES              │
└─────────────────────────────────────────────────────┘
                        ↓
          Browser sends session cookie
                        ↓
         Flask loads session from cookie
                        ↓
┌─────────────────────────────────────────────────────┐
│         @app.before_request runs                     │
│         add_user_to_g() executes                     │
└─────────────────────────────────────────────────────┘
                        ↓
         Check: "curr_user" in session?
              ↓                    ↓
            YES                   NO
              ↓                    ↓
    g.user = User.query      g.user = None
            .get(5)
              ↓                    ↓
┌─────────────────────────────────────────────────────┐
│            Route handler executes                    │
│            Can access g.user                         │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│            Template renders                          │
│            Can use {{ g.user.username }}             │
└─────────────────────────────────────────────────────┘
                        ↓
              Response sent to browser
                        ↓
              g object destroyed
                        ↓
         (Fresh g on next request)
