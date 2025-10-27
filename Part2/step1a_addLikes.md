## **Part Two: Add Likes**

**Do This Without AJAX/JavaScript**

Eventually, this would be a fine feature to integrate with JS/AJAX — that’s even a further study possibility!

For now, though: please build this as a pure backend feature in Flask. Liking a warble should NOT be done via AJAX right now.

Add a new feature that allows a user to “like” a warble. They should only be able to like warbles written by other users. They should put a star (or some other similar symbol) next to liked warbles.

They should be able to unlike a warble, by clicking on that star.

On a profile page, it should show how many warblers that user has liked, and this should link to a page showing their liked warbles.

#########################################################


Summary of Implementation
1. Fixed Database Model (models.py)
Problem: The unique=True on message_id prevented multiple users from liking the same message.
Solution:
python# Removed unique=True from message_id
# Added composite unique constraint
__table_args__ = (
    db.UniqueConstraint('user_id', 'message_id', name='unique_user_message_like'),
)
Now multiple users can like the same message, but each user can only like it once!

2. Added Three Routes (app.py)
POST /messages/<id>/like

Like a message
Prevents self-likes
Prevents duplicate likes
Redirects to homepage

POST /messages/<id>/unlike

Unlike a message
Safe if not liked
Redirects to homepage

GET /users/<id>/likes

View user's liked messages
Shows dedicated likes page
Can unlike from this page


3. Updated Templates
users/detail.html - Profile Stats
html<li class="stat">
  <p class="small">Likes</p>
  <h4>
    <a href="/users/{{ user.id }}/likes">{{ user.likes | length }}</a>
  </h4>
</li>
```
- Shows count of liked messages
- Clickable link to likes page

#### **`users/likes.html`** - NEW Likes Page
- Displays all messages user has liked
- Unlike button on each message
- Shows "No liked messages yet" if empty

#### **`home.html`** - NEW Homepage
- Like/unlike buttons on each message
- Star icon indicator
- Blue star = liked, Gray star = not liked
- No button on own messages

#### **`users/show.html`** - Profile Messages
- Like buttons on messages
- Only shows when viewing other users

#### **`messages/show.html`** - Individual Message
- Like/unlike button with text
- Only shows for other users' messages

---

### 4. **Visual Indicators**

**Star Button States:**

**Not Liked:**
- Gray/outlined star
- `btn-secondary` class
- Clicking = like

**Liked:**
- Blue/filled star
- `btn-primary` class
- Clicking = unlike

---

### 5. **Security Features**

✅ **Authentication Required** - Must be logged in  
✅ **Self-Like Prevention** - Cannot like own messages  
✅ **Duplicate Prevention** - Cannot like same message twice  
✅ **Database Constraints** - Enforced at database level  
✅ **Cascade Deletes** - Likes deleted with user/message  

---

## How It Works

### Like Flow:
```
1. User sees gray star on message
2. Clicks star button
3. POST to /messages/123/like
4. Database adds like record
5. Page refreshes
6. Star is now blue
```

### Unlike Flow:
```
1. User sees blue star on liked message
2. Clicks star button
3. POST to /messages/123/unlike
4. Database removes like record
5. Page refreshes
6. Star is now gray
```

### View Likes:
```
1. User clicks "Likes" count on profile
2. Navigate to /users/123/likes
3. See all liked messages
4. Can unlike from this page