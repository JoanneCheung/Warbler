# Warbler - Setup and Run Guide

## Quick Start

### 1. Create Database
```bash
createdb warbler
```

### 2. Set Up Database Schema
```bash
python seed.py
```

This will:
- Create all tables
- Add sample users
- Add sample messages
- Set up following relationships

### 3. Run the Application
```bash
python app.py
```

Or with Flask:
```bash
flask run
```

### 4. Access the Application
Open your browser and go to:
```
http://localhost:5000
```

---

## Detailed Setup Instructions

### Prerequisites

Make sure you have installed:
- Python 3.7+
- PostgreSQL
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
pip install flask
pip install flask-sqlalchemy
pip install flask-wtf
pip install flask-bcrypt
pip install psycopg2-binary
pip install email-validator
```

Or if you have a requirements.txt:
```bash
pip install -r requirements.txt
```

### Step 2: Set Up PostgreSQL Database

```bash
# Create the main database
createdb warbler

# Optionally, create test database if not already done
createdb warbler-test
```

### Step 3: Configure Environment (Optional)

Create a `.env` file (optional):
```bash
DATABASE_URL=postgresql:///warbler
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
```

### Step 4: Initialize Database with Seed Data

```bash
python seed.py
```

This creates:
- Sample users (testuser, abc, efg, hij, testing)
- Sample messages/warbles
- Following relationships
- All necessary tables

### Step 5: Run the Application

**Option A: Using python directly**
```bash
python app.py
```

**Option B: Using Flask command**
```bash
export FLASK_APP=app.py
flask run
```

**Option C: With debug mode**
```bash
export FLASK_ENV=development
python app.py
```

---

## Accessing the Application

### Main URLs

- **Homepage:** http://localhost:5000/
- **Signup:** http://localhost:5000/signup
- **Login:** http://localhost:5000/login

### Default Test Users (from seed.py)

If you ran `seed.py`, you can login with:

**User 1:**
- Username: `testuser`
- Password: `testuser`

**User 2:**
- Username: `abc`
- Password: `password`

**User 3:**
- Username: `efg`
- Password: `password`

**User 4:**
- Username: `hij`
- Password: `password`

**User 5:**
- Username: `testing`
- Password: `secret`

---

## Features to Try

### 1. Authentication
- Sign up for a new account
- Log in with existing account
- Log out

### 2. Profile Management
- View your profile
- Edit your profile (bio, image URLs)
- Delete your account

### 3. Following System
- Follow other users
- Unfollow users
- View who you're following
- View your followers

### 4. Messages (Warbles)
- Create new messages (140 characters max)
- View individual messages
- Delete your messages
- See homepage feed with messages from followed users

### 5. Likes System ⭐ NEW
- Like messages from other users
- Unlike messages
- View your liked messages
- See star indicators on messages

---

## Troubleshooting

### Issue: Database doesn't exist
```bash
createdb warbler
```

### Issue: Tables don't exist
```bash
python seed.py
```

### Issue: Port 5000 already in use
```bash
# Use a different port
flask run --port 5001
```

Or in app.py, change:
```python
app.run(debug=True, port=5001)
```

### Issue: Import errors
```bash
pip install flask flask-sqlalchemy flask-wtf flask-bcrypt psycopg2-binary
```

### Issue: Can't connect to PostgreSQL
Make sure PostgreSQL is running:
```bash
# macOS
brew services start postgresql

# Linux
sudo service postgresql start
```

### Issue: Debug Toolbar errors
Comment out in app.py:
```python
# toolbar = DebugToolbarExtension(app)
```

---

## Application Structure

```
warbler/
├── app.py              # Main application file
├── models.py           # Database models
├── forms.py            # WTForms form classes
├── seed.py             # Database seeding script
├── templates/          # HTML templates
│   ├── base.html
│   ├── home.html
│   ├── users/
│   │   ├── detail.html
│   │   ├── index.html
│   │   ├── show.html
│   │   ├── likes.html  ⭐ NEW
│   │   └── ...
│   └── messages/
│       ├── new.html
│       ├── show.html
│       └── ...
├── static/             # CSS, JS, images
│   ├── stylesheets/
│   └── images/
└── tests/              # Test files
    ├── test_user_model.py
    ├── test_message_model.py
    ├── test_user_views.py
    └── test_message_views.py
```

---

## Key Routes

### Public Routes
- `GET /` - Homepage (landing page if not logged in)
- `GET /signup` - Signup form
- `POST /signup` - Process signup
- `GET /login` - Login form
- `POST /login` - Process login
- `GET /users` - List all users
- `GET /users/<id>` - View user profile

### Protected Routes (Require Login)
- `POST /logout` - Logout
- `GET /users/profile` - Edit profile form
- `POST /users/profile` - Update profile
- `POST /users/delete` - Delete account
- `GET /users/<id>/following` - View following list
- `GET /users/<id>/followers` - View followers list
- `GET /users/<id>/likes` - View liked messages ⭐ NEW
- `POST /users/follow/<id>` - Follow user
- `POST /users/stop-following/<id>` - Unfollow user
- `GET /messages/new` - New message form
- `POST /messages/new` - Create message
- `GET /messages/<id>` - View message
- `POST /messages/<id>/delete` - Delete message (owner only)
- `POST /messages/<id>/like` - Like message ⭐ NEW
- `POST /messages/<id>/unlike` - Unlike message ⭐ NEW

---

## Database Schema

### Users Table
- id (primary key)
- email (unique)
- username (unique)
- image_url
- header_image_url
- bio
- location
- password (hashed)

### Messages Table
- id (primary key)
- text (max 140 chars)
- timestamp
- user_id (foreign key)

### Follows Table
- user_being_followed_id (composite primary key)
- user_following_id (composite primary key)

### Likes Table ⭐ NEW
- id (primary key)
- user_id (foreign key)
- message_id (foreign key)
- Unique constraint on (user_id, message_id)

---

## Development Tips

### Running in Debug Mode
```python
# In app.py, at the bottom:
if __name__ == '__main__':
    app.run(debug=True)
```

Debug mode features:
- Auto-reload on code changes
- Detailed error pages
- Interactive debugger

### Viewing Database
```bash
# Connect to database
psql warbler

# View tables
\dt

# View users
SELECT * FROM users;

# View messages
SELECT * FROM messages;

# View likes
SELECT * FROM likes;

# Exit
\q
```

### Resetting Database
```bash
# Drop and recreate
dropdb warbler
createdb warbler
python seed.py
```

---

## Production Considerations

### Before Deploying

1. **Set SECRET_KEY:**
   ```python
   # Use environment variable
   app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key')
   ```

2. **Disable Debug Mode:**
   ```python
   app.run(debug=False)
   ```

3. **Set Secure Database URL:**
   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
   ```

4. **Enable CSRF Protection:**
   Already enabled by default with WTForms

5. **Use Production WSGI Server:**
   ```bash
   pip install gunicorn
   gunicorn app:app
   ```

---

## Common User Flows

### New User Flow
1. Visit homepage
2. Click "Sign up"
3. Fill in username, email, password
4. Submit form
5. Redirected to homepage (logged in)
6. See empty feed (no following yet)
7. Browse users to follow
8. Follow some users
9. Homepage now shows their messages

### Existing User Flow
1. Visit homepage
2. Click "Log in"
3. Enter username and password
4. Redirected to homepage
5. See feed with messages from followed users
6. Create new warbles
7. Like/unlike messages
8. View liked messages

### Message Flow
1. Click "New Warble"
2. Type message (max 140 chars)
3. Submit
4. Redirected to profile
5. Message appears in feed
6. Other users can like it

### Like Flow
1. See message in feed
2. Click star icon (gray)
3. Star turns blue (liked)
4. Click again to unlike
5. Star turns gray again
6. View all likes on profile

---

## Security Features

✅ **Password Hashing** - Bcrypt  
✅ **CSRF Protection** - WTForms  
✅ **Session Management** - Flask sessions  
✅ **Authorization Checks** - Route protection  
✅ **SQL Injection Prevention** - SQLAlchemy ORM  
✅ **XSS Prevention** - Jinja2 auto-escaping  

---

## Need Help?

### Check the docs:
- Flask: https://flask.palletsprojects.com/
- SQLAlchemy: https://www.sqlalchemy.org/
- WTForms: https://wtforms.readthedocs.io/

### Common issues:
- Database not created → `createdb warbler`
- No data → `python seed.py`
- Port in use → Use different port
- Import errors → Install dependencies

---

## Enjoy Warbler! 🐦

Your Twitter clone is ready to use with:
- User authentication
- Following system
- Message posting
- Likes functionality ⭐
- Comprehensive tests
- Security features

Start the app and start warbling! 🎉