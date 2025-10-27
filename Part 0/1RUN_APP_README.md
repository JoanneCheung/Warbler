# 🐦 Run Warbler - Quick Start

## Automated Setup (Recommended)

### 1. Run the setup script: DO NIT USE         
### DO NOT USE ```bash
### DO NOT USEchmod +x setup_and_run.sh
### DO NOT USE./setup_and_run.sh
### DO NOT USE```

### DO NOT USEThis will:
### DO NOT USE- ✅ Check for Python and PostgreSQL
### DO NOT USE- ✅ Create the database
### DO NOT USE- ✅ Install required packages
### DO NOT USE- ✅ Seed sample data
### DO NOT USE- ✅ Start the application

### DO NOT USE### 2. Access the app:
### DO NOT USE```
### DO NOT USEhttp://localhost:5000
### DO NOT USE```

### 3. Login with test users:
- Username: `testuser` | Password: `testuser`
- Username: `abc` | Password: `password`
- Username: `efg` | Password: `password`

---

## Manual Setup

### Step 1: Create Database
```bash
createdb warbler
```

### Step 2: Install Dependencies
```bash
pip install flask flask-sqlalchemy flask-wtf flask-bcrypt psycopg2-binary email-validator
```

### Step 3: Seed Database
```bash
python seed.py
```

### Step 4: Run App
```bash
python app.py
```

### Step 5: Open Browser
```
http://localhost:5000
```

Here are the test users from the seed data:
Test Users:
User 1:

Username: testuser
Password: testuser

User 2:

Username: abc
Password: password

User 3:

Username: efg
Password: password

User 4:

Username: hij
Password: password

User 5:

Username: testing
Password: secret
---


## Features to Try

### 🔐 Authentication
- Sign up for a new account
- Log in and log out

### 👤 Profile
- View user profiles
- Edit your profile
- Add bio and images

### 👥 Following
- Follow other users
- View following/followers lists
- See who follows you

### 💬 Messages (Warbles)
- Post messages (140 characters)
- View message feed
- Delete your messages

### ⭐ Likes (NEW!)
- Like messages from other users
- Unlike messages
- View all your liked messages
- See star indicators on messages

---

## Troubleshooting

### Database doesn't exist
```bash
createdb warbler
```

### No sample data
```bash
python seed.py
```

### Port 5000 in use
```bash
python app.py --port 5001
```

Or edit `app.py`:
```python
app.run(debug=True, port=5001)
```

### Missing packages
```bash
pip install flask flask-sqlalchemy flask-wtf flask-bcrypt psycopg2-binary
```

---

## Test Users

After running `seed.py`, you can login with:

| Username | Password |
|----------|----------|
| testuser | testuser |
| abc      | password |
| efg      | password |
| hij      | password |
| testing  | secret   |

---

## Key URLs

- **Homepage:** http://localhost:5000/
- **Signup:** http://localhost:5000/signup
- **Login:** http://localhost:5000/login
- **Users:** http://localhost:5000/users

---

## Stopping the App

Press `CTRL+C` in the terminal where the app is running.

---

## Need Help?

Check the complete guide: **RUN_APP_GUIDE.md**

---

**Enjoy Warbling! 🐦✨**