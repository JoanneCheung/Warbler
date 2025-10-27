# Likes Feature Implementation - Documentation

## Overview

This document details the complete implementation of the likes/favorites feature for Warbler, allowing users to like and unlike messages (warbles) from other users. The implementation is entirely backend-driven using Flask (no AJAX/JavaScript), with full integration across the application.

---

## Table of Contents

1. [Feature Requirements](#feature-requirements)
2. [Database Model Fix](#database-model-fix)
3. [Routes Implementation](#routes-implementation)
4. [Template Updates](#template-updates)
5. [User Experience](#user-experience)
6. [Testing Guide](#testing-guide)
7. [Security Considerations](#security-considerations)

---

## Feature Requirements

### Core Requirements ✅

1. ✅ **Like Messages** - Users can like warbles from other users
2. ✅ **Unlike Messages** - Users can remove their likes
3. ✅ **Self-Like Prevention** - Users cannot like their own messages
4. ✅ **Visual Indicator** - Star icon shows liked status
5. ✅ **Likes Count** - Profile shows count of messages user has liked
6. ✅ **Likes Page** - Dedicated page showing all liked messages
7. ✅ **No AJAX** - Pure backend implementation with page refreshes

---

## Database Model Fix

### Problem with Original Model

The original `Likes` model had a critical bug:

```python
# BROKEN - Only one user could like each message!
message_id = db.Column(
    db.Integer,
    db.ForeignKey('messages.id', ondelete='cascade'),
    unique=True  # ❌ WRONG!
)
```

**Issue:** The `unique=True` constraint prevented multiple users from liking the same message.

### Fixed Model

**File:** `models.py` (lines 30-52)

```python
class Likes(db.Model):
    """Mapping user likes to warbles."""

    __tablename__ = 'likes' 

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id', ondelete='cascade')
    )

    message_id = db.Column(
        db.Integer,
        db.ForeignKey('messages.id', ondelete='cascade')
    )

    __table_args__ = (
        db.UniqueConstraint('user_id', 'message_id', name='unique_user_message_like'),
    )
```

**Changes Made:**
1. ✅ Removed `unique=True` from `message_id`
2. ✅ Added composite unique constraint on `(user_id, message_id)`
3. ✅ Prevents duplicate likes from same user
4. ✅ Allows multiple users to like same message

**Database Schema:**

```sql
CREATE TABLE likes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    message_id INTEGER REFERENCES messages(id) ON DELETE CASCADE,
    UNIQUE (user_id, message_id)
);
```

### Relationship in User Model

The User model already has the relationship defined:

```python
class User(db.Model):
    # ... other fields ...
    
    likes = db.relationship(
        'Message',
        secondary="likes"
    )
```

**What This Enables:**
```python
# Add like
g.user.likes.append(message)

# Remove like
g.user.likes.remove(message)

# Check if liked
if message in g.user.likes:
    # User has liked this message

# Get all liked messages
liked_messages = g.user.likes
```

---

## Routes Implementation

### File Modified

**File:** `app.py`  
**Import Added:** `Likes` to imports  
**Routes Added:** 3 new routes

### Import Update

```python
from models import db, connect_db, User, Message, Likes
```

### Route 1: Like a Message

**Route:** `POST /messages/<message_id>/like`  
**Location:** Lines 307-328

```python
@app.route('/messages/<int:message_id>/like', methods=["POST"])
def add_like(message_id):
    """Like a message."""

    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")

    msg = Message.query.get_or_404(message_id)
    
    # Prevent users from liking their own messages
    if msg.user_id == g.user.id:
        flash("You cannot like your own messages.", "danger")
        return redirect("/")
    
    # Check if already liked
    if msg in g.user.likes:
        flash("You already liked this message.", "warning")
        return redirect("/")
    
    g.user.likes.append(msg)
    db.session.commit()

    return redirect("/")
```

**Features:**
- ✅ Authentication check (must be logged in)
- ✅ Prevents self-likes
- ✅ Prevents duplicate likes
- ✅ Uses SQLAlchemy relationship (no manual INSERT)
- ✅ Redirects to homepage

**Flow:**
```
User clicks like button
         ↓
POST /messages/123/like
         ↓
Check if logged in
         ↓
Get message from database
         ↓
Check if own message (reject if yes)
         ↓
Check if already liked (reject if yes)
         ↓
Add to g.user.likes
         ↓
Commit to database
         ↓
Redirect to homepage
         ↓
Star appears filled/colored
```

### Route 2: Unlike a Message

**Route:** `POST /messages/<message_id>/unlike`  
**Location:** Lines 331-343

```python
@app.route('/messages/<int:message_id>/unlike', methods=["POST"])
def remove_like(message_id):
    """Unlike a message."""

    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")

    msg = Message.query.get_or_404(message_id)
    
    if msg in g.user.likes:
        g.user.likes.remove(msg)
        db.session.commit()

    return redirect("/")
```

**Features:**
- ✅ Authentication check
- ✅ Safe if message not liked (no error)
- ✅ Uses SQLAlchemy relationship
- ✅ Redirects to homepage

**Flow:**
```
User clicks unlike button
         ↓
POST /messages/123/unlike
         ↓
Check if logged in
         ↓
Get message from database
         ↓
Check if in likes list
         ↓
Remove from g.user.likes
         ↓
Commit to database
         ↓
Redirect to homepage
         ↓
Star appears empty/outlined
```

### Route 3: Show Liked Messages

**Route:** `GET /users/<user_id>/likes`  
**Location:** Lines 346-355

```python
@app.route('/users/<int:user_id>/likes')
def show_likes(user_id):
    """Show list of messages this user has liked."""

    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")

    user = User.query.get_or_404(user_id)
    return render_template('users/likes.html', user=user, messages=user.likes)
```

**Features:**
- ✅ Authentication check
- ✅ Works for any user (not just current user)
- ✅ Uses `user.likes` relationship
- ✅ Renders dedicated template

**Template Context:**
- `user`: The user whose likes are being viewed
- `messages`: List of Message objects the user has liked

---

## Template Updates

### 1. User Profile Stats (`users/detail.html`)

**Change:** Updated likes stat to show count and link

**Before:**
```html
<li class="stat">
  <p class="small">Likes</p>
  <h4>TBD</h4>
</li>
```

**After:**
```html
<li class="stat">
  <p class="small">Likes</p>
  <h4>
    <a href="/users/{{ user.id }}/likes">{{ user.likes | length }}</a>
  </h4>
</li>
```

**Features:**
- ✅ Shows count of liked messages
- ✅ Clickable link to likes page
- ✅ Uses Jinja2 `| length` filter

### 2. Liked Messages Page (`users/likes.html`)

**New File:** Created to display user's liked messages

```html
{% extends 'users/detail.html' %}
{% block user_details %}
  <div class="col-sm-9">
    <div class="row">

      {% if messages|length == 0 %}
        <div class="col-12">
          <p>No liked messages yet.</p>
        </div>
      {% else %}

        {% for message in messages %}
          <div class="col-sm-12">
            <ul class="list-group" id="messages">
              <li class="list-group-item">
                <!-- Message content -->
                <form method="POST" action="/messages/{{ message.id }}/unlike">
                  <button class="btn btn-sm btn-primary">
                    <i class="fa fa-star"></i> 
                  </button>
                </form>
              </li>
            </ul>
          </div>
        {% endfor %}

      {% endif %}

    </div>
  </div>
{% endblock %}
```

**Features:**
- ✅ Extends detail.html (shows user header)
- ✅ Displays all liked messages
- ✅ Shows "No liked messages yet" if empty
- ✅ Unlike button on each message
- ✅ Star icon is filled/primary (indicating liked)

### 3. Homepage Feed (`home.html`)

**New File:** Created with like/unlike buttons

**Key Features:**

```html
{% for msg in messages %}
  <li class="list-group-item">
    <!-- Message content -->
    
    {% if g.user %}
      <form method="POST" 
            action="/messages/{{ msg.id }}/{% if msg in g.user.likes %}unlike{% else %}like{% endif %}">
        {% if msg.user_id != g.user.id %}
          <button class="
            btn 
            btn-sm 
            {{"btn-primary" if msg in g.user.likes else "btn-secondary"}}"
          >
            <i class="fa fa-star"></i> 
          </button>
        {% endif %}
      </form>
    {% endif %}
  </li>
{% endfor %}
```

**Logic:**
1. Check if user is logged in (`{% if g.user %}`)
2. Determine form action: `like` or `unlike`
3. Don't show button for own messages
4. Style button based on liked status:
   - Liked: `btn-primary` (filled/colored)
   - Not liked: `btn-secondary` (outlined/gray)

### 4. User Profile Messages (`users/show.html`)

**Updated:** Added like/unlike buttons to messages on profile

```html
{% for message in messages %}
  <li class="list-group-item">
    <!-- Message content -->
    
    {% if g.user and g.user.id != user.id %}
      <form method="POST" 
            action="/messages/{{ message.id }}/{% if message in g.user.likes %}unlike{% else %}like{% endif %}">
        <button class="
          btn 
          btn-sm 
          {{"btn-primary" if message in g.user.likes else "btn-secondary"}}"
        >
          <i class="fa fa-star"></i> 
        </button>
      </form>
    {% endif %}
  </li>
{% endfor %}
```

**Note:** Only shows like button if:
- User is logged in (`g.user` exists)
- Viewing someone else's profile (`g.user.id != user.id`)

### 5. Individual Message View (`messages/show.html`)

**Updated:** Added like/unlike button with text label

```html
{% if g.user and g.user.id != message.user.id %}
  <form method="POST" 
        action="/messages/{{ message.id }}/{% if message in g.user.likes %}unlike{% else %}like{% endif %}">
    <button class="
      btn 
      btn-sm 
      {{"btn-primary" if message in g.user.likes else "btn-secondary"}}"
    >
      <i class="fa fa-star"></i> 
      {% if message in g.user.likes %}Unlike{% else %}Like{% endif %}
    </button>
  </form>
{% endif %}
```

**Features:**
- ✅ Text label: "Like" or "Unlike"
- ✅ Star icon
- ✅ Only shows for other users' messages

---

## User Experience

### Like Flow

```
User scrolls through homepage feed
         ↓
Sees interesting message from another user
         ↓
Clicks gray star button
         ↓
Page refreshes
         ↓
Star is now blue/filled
         ↓
Message added to user's likes
```

### Unlike Flow

```
User sees liked message (blue star)
         ↓
Clicks blue star button
         ↓
Page refreshes
         ↓
Star is now gray/outlined
         ↓
Message removed from user's likes
```

### View Likes Flow

```
User visits profile (own or another user's)
         ↓
Sees "Likes" stat with count
         ↓
Clicks on likes count
         ↓
Navigated to /users/123/likes
         ↓
Sees list of all liked messages
         ↓
Can unlike messages from this page
```

---

## Visual Indicators

### Star Button States

**Not Liked (Default):**
```html
<button class="btn btn-sm btn-secondary">
  <i class="fa fa-star"></i>
</button>
```
- Gray/outlined star
- Secondary button style
- Action: Like

**Liked:**
```html
<button class="btn btn-sm btn-primary">
  <i class="fa fa-star"></i>
</button>
```
- Blue/filled star
- Primary button style
- Action: Unlike

### Where Stars Appear

| Location | Shows Star? | Condition |
|----------|-------------|-----------|
| Homepage feed | ✅ Yes | If not own message |
| User profile | ✅ Yes | If viewing other user's profile |
| Likes page | ✅ Yes | Always (all are liked) |
| Individual message | ✅ Yes | If not own message |
| Own profile | ❌ No | Cannot like own messages |

---

## Security Considerations

### 1. Authentication Required

All like/unlike routes check authentication:

```python
if not g.user:
    flash("Access unauthorized.", "danger")
    return redirect("/")
```

**Protection Against:**
- Anonymous users liking messages
- Unauthorized access

### 2. Self-Like Prevention

```python
if msg.user_id == g.user.id:
    flash("You cannot like your own messages.", "danger")
    return redirect("/")
```

**Protection Against:**
- Users gaming the system
- Artificial engagement inflation

### 3. Duplicate Like Prevention

```python
if msg in g.user.likes:
    flash("You already liked this message.", "warning")
    return redirect("/")
```

**Protection Against:**
- Database constraint violations
- Double-counting likes

### 4. Database Constraints

```python
__table_args__ = (
    db.UniqueConstraint('user_id', 'message_id', name='unique_user_message_like'),
)
```

**Protection Against:**
- Race conditions
- Concurrent like requests
- Data integrity issues

### 5. Cascade Deletes

```python
user_id = db.Column(
    db.Integer,
    db.ForeignKey('users.id', ondelete='cascade')
)

message_id = db.Column(
    db.Integer,
    db.ForeignKey('messages.id', ondelete='cascade')
)
```

**Ensures:**
- Likes deleted when user is deleted
- Likes deleted when message is deleted
- No orphaned records

---

## Testing Guide

### Manual Testing Checklist

#### Basic Functionality
- [ ] Can like a message from homepage
- [ ] Can unlike a message from homepage
- [ ] Star changes from gray to blue when liked
- [ ] Star changes from blue to gray when unliked
- [ ] Likes count increases when liking
- [ ] Likes count decreases when unliking

#### Self-Like Prevention
- [ ] Cannot see like button on own messages (homepage)
- [ ] Cannot see like button on own messages (profile)
- [ ] Attempting to like own message via direct POST shows error
- [ ] Error message: "You cannot like your own messages."

#### Multiple Users
- [ ] User A can like User B's message
- [ ] User B can also like the same message
- [ ] Both likes are recorded separately
- [ ] Each user's likes count is independent

#### Likes Page
- [ ] Clicking likes count goes to likes page
- [ ] Likes page shows all liked messages
- [ ] Shows "No liked messages yet" if none
- [ ] Can unlike from likes page
- [ ] Unliking removes message from page (on refresh)

#### Edge Cases
- [ ] Liking already-liked message shows warning
- [ ] Warning message: "You already liked this message."
- [ ] Unliking non-liked message doesn't error
- [ ] Deleted messages remove associated likes
- [ ] Deleted user removes their likes

#### Authorization
- [ ] Logged-out users cannot like messages
- [ ] Logged-out users redirected when accessing /users/X/likes
- [ ] Cannot like messages by manipulating POST request
- [ ] Flash message: "Access unauthorized."

### Database Testing

**Check Constraints:**
```sql
-- Should succeed
INSERT INTO likes (user_id, message_id) VALUES (1, 5);

-- Should fail (duplicate)
INSERT INTO likes (user_id, message_id) VALUES (1, 5);

-- Should succeed (different user)
INSERT INTO likes (user_id, message_id) VALUES (2, 5);
```

**Check Cascade Deletes:**
```sql
-- Create like
INSERT INTO likes (user_id, message_id) VALUES (1, 5);

-- Delete message
DELETE FROM messages WHERE id = 5;

-- Check like was deleted
SELECT * FROM likes WHERE message_id = 5;  -- Should return 0 rows
```

### Testing Scenarios

#### Scenario 1: New User Likes First Message

```
1. User signs up
2. Visits homepage
3. Sees messages from followed users
4. Clicks gray star on first message
5. Page refreshes
6. Star is now blue
7. Visits profile
8. Sees "Likes: 1"
9. Clicks likes count
10. Sees the liked message
```

#### Scenario 2: Power User with Many Likes

```
1. User has liked 50 messages
2. Visits own profile
3. Sees "Likes: 50"
4. Clicks likes count
5. Sees list of 50 liked messages
6. Scrolls through list
7. Clicks unlike on one message
8. Page refreshes
9. Message removed from list
10. Count now shows "Likes: 49"
```

#### Scenario 3: Attempting Self-Like

```
1. User creates new message
2. Message appears on homepage
3. No star button visible on own message
4. User manually POSTs to /messages/123/like
5. Flash error: "You cannot like your own messages."
6. Redirected to homepage
7. Message still not liked
```

---

## Database Queries

### Get User's Liked Messages

```python
# In Python
user.likes  # Returns list of Message objects

# Generated SQL
SELECT messages.*
FROM messages
JOIN likes ON likes.message_id = messages.id
WHERE likes.user_id = ?
```

### Check If User Liked Message

```python
# In Python
if message in g.user.likes:
    # Liked

# Generated SQL
SELECT 1
FROM likes
WHERE likes.user_id = ? AND likes.message_id = ?
```

### Add Like

```python
# In Python
g.user.likes.append(message)
db.session.commit()

# Generated SQL
INSERT INTO likes (user_id, message_id)
VALUES (?, ?)
```

### Remove Like

```python
# In Python
g.user.likes.remove(message)
db.session.commit()

# Generated SQL
DELETE FROM likes
WHERE user_id = ? AND message_id = ?
```

---

## Performance Considerations

### Potential N+1 Query Issue

**Problem:** Checking `if message in g.user.likes` for each message

```python
# In template
{% for msg in messages %}
  {% if msg in g.user.likes %}  <!-- This checks each message -->
```

**Current Approach:**
- SQLAlchemy loads `g.user.likes` once
- In-memory check for each message
- Acceptable for reasonable number of likes

**If Performance Issues:**

```python
# In route, get liked message IDs
liked_ids = {msg.id for msg in g.user.likes}

# In template
{% if msg.id in liked_ids %}
```

Or use eager loading:

```python
from sqlalchemy.orm import joinedload

g.user = User.query.options(joinedload(User.likes)).get(user_id)
```

### Database Indexing

**Recommended Indexes:**

```sql
-- For finding likes by user
CREATE INDEX idx_likes_user_id ON likes(user_id);

-- For finding likes by message  
CREATE INDEX idx_likes_message_id ON likes(message_id);

-- For preventing duplicates (created by UNIQUE constraint)
CREATE UNIQUE INDEX idx_likes_user_message ON likes(user_id, message_id);
```

---

## Future Enhancements

### Possible Improvements

1. **AJAX Implementation**
   - Like/unlike without page refresh
   - Instant visual feedback
   - Better user experience

2. **Like Count on Messages**
   - Show total likes each message has
   - Popular messages highlighted

3. **Like Notifications**
   - Notify users when their messages are liked
   - Activity feed

4. **Unlike from Anywhere**
   - Currently redirects to homepage
   - Could redirect to previous page

5. **Bulk Unlike**
   - Select multiple messages to unlike
   - "Unlike all" button

6. **Like Analytics**
   - Most liked messages
   - Trending content
   - User engagement metrics

### Example: AJAX Implementation

```javascript
// In template
<button class="like-btn" data-message-id="{{ msg.id }}">
  <i class="fa fa-star"></i>
</button>

<script>
$('.like-btn').on('click', function(e) {
  e.preventDefault();
  let messageId = $(this).data('message-id');
  let isLiked = $(this).hasClass('btn-primary');
  
  $.post(`/messages/${messageId}/${isLiked ? 'unlike' : 'like'}`, (data) => {
    $(this).toggleClass('btn-primary btn-secondary');
  });
});
</script>
```

---

## Troubleshooting

### Issue 1: Star Doesn't Change Color

**Symptoms:**
- Click star button
- Page refreshes
- Star still gray

**Possible Causes:**
1. Database not committing
2. Template condition wrong
3. Form action incorrect

**Debug Steps:**
```python
# In route, add print statements
print(f"User {g.user.id} liking message {message_id}")
print(f"Before: {message in g.user.likes}")
g.user.likes.append(message)
db.session.commit()
print(f"After: {message in g.user.likes}")
```

### Issue 2: Can Like Own Messages

**Symptoms:**
- Star button appears on own messages
- Can like own messages

**Cause:**
- Missing or incorrect template condition

**Solution:**
```html
{% if g.user and g.user.id != message.user.id %}
  <!-- Like button -->
{% endif %}
```

### Issue 3: Multiple Users Can't Like Same Message

**Symptoms:**
- First user likes message successfully
- Second user gets error trying to like same message

**Cause:**
- `unique=True` still on `message_id` column

**Solution:**
- Apply the model fix described in this document
- Recreate database or run migration

### Issue 4: Likes Page Shows All Messages

**Symptoms:**
- Likes page shows messages user hasn't liked

**Cause:**
- Wrong variable passed to template

**Solution:**
```python
# Should be:
return render_template('users/likes.html', user=user, messages=user.likes)

# Not:
return render_template('users/likes.html', user=user, messages=Message.query.all())
```

---

## Summary of Changes

### Files Modified

| File | Type | Changes |
|------|------|---------|
| `models.py` | Model | Fixed Likes model unique constraint |
| `app.py` | Routes | Added 3 new routes (like, unlike, show likes) |
| `users/detail.html` | Template | Updated likes stat with count and link |
| `users/likes.html` | Template | NEW - Display liked messages |
| `home.html` | Template | NEW - Homepage with like buttons |
| `users/show.html` | Template | Added like buttons to profile messages |
| `messages/show.html` | Template | Added like button to individual message |

### New Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/messages/<id>/like` | POST | Like a message |
| `/messages/<id>/unlike` | POST | Unlike a message |
| `/users/<id>/likes` | GET | View user's liked messages |

### Database Changes Required

```sql
-- Remove old unique constraint (if exists)
ALTER TABLE likes DROP CONSTRAINT IF EXISTS likes_message_id_key;

-- Add composite unique constraint
ALTER TABLE likes ADD CONSTRAINT unique_user_message_like UNIQUE (user_id, message_id);
```

---

## Files Summary

**Modified Files:**
- ✅ `models.py` - Fixed Likes model
- ✅ `app.py` - Added like/unlike/show_likes routes
- ✅ `users/detail.html` - Updated likes stat
- ✅ `users/show.html` - Added like buttons
- ✅ `messages/show.html` - Added like button

**New Files:**
- ✅ `users/likes.html` - Liked messages page
- ✅ `home.html` - Homepage with likes

---

## Conclusion

The likes feature is now fully implemented with:

✅ **Backend Routes** - Like, unlike, and view likes  
✅ **Database Model** - Fixed for multiple users  
✅ **Templates** - Integrated throughout the app  
✅ **Security** - Authentication and self-like prevention  
✅ **User Experience** - Visual indicators and dedicated page  
✅ **No JavaScript** - Pure Flask implementation  

Users can now engage with content by liking messages from other users, view their collection of liked messages, and see visual feedback throughout the application—all without requiring JavaScript or AJAX!

---

## References

- [SQLAlchemy Relationships](https://docs.sqlalchemy.org/en/14/orm/relationship_api.html)
- [Flask Form Handling](https://flask.palletsprojects.com/en/2.3.x/patterns/wtforms/)
- [Jinja2 Template Conditionals](https://jinja.palletsprojects.com/en/3.1.x/templates/#if)
- [Font Awesome Icons](https://fontawesome.com/icons/star)