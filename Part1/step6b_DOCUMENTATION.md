# Homepage Feed Filter - Documentation

## Overview

This document details the fix to the homepage feed to show only messages (warbles) from users that the logged-in user is following, plus their own messages, rather than showing all messages from all users.

---

## Implementation Summary

### File Modified

**File:** `app.py`  
**Route:** `/` (homepage)  
**Lines Modified:** 314-324

### Change Type

**Fix** - Corrected feed filtering logic to match intended behavior

---

## The Problem

### Before Fix

```python
if g.user:
    messages = (Message
                .query
                .order_by(Message.timestamp.desc())
                .limit(100)
                .all())
```

**Issues:**
- ❌ Showed ALL messages from ALL users
- ❌ Ignored user's following relationships
- ❌ No personalization of feed
- ❌ Not typical social media behavior
- ❌ Didn't match the docstring description

**Result:** Every logged-in user saw the exact same feed of all messages.

---

## The Solution

### After Fix

```python
if g.user:
    # Get IDs of users that the logged-in user follows, plus their own ID
    following_ids = [user.id for user in g.user.following]
    following_ids.append(g.user.id)

    messages = (Message
                .query
                .filter(Message.user_id.in_(following_ids))
                .order_by(Message.timestamp.desc())
                .limit(100)
                .all())
```

**Improvements:**
- ✅ Shows only messages from followed users
- ✅ Includes the user's own messages
- ✅ Personalized feed for each user
- ✅ Matches typical social media behavior
- ✅ Matches the docstring description

**Result:** Each user sees a personalized feed of messages from people they follow, plus their own messages.

---

## Technical Implementation

### Step 1: Get Following IDs

```python
following_ids = [user.id for user in g.user.following]
```

**What This Does:**
- Accesses `g.user.following` relationship (defined in User model)
- Creates list comprehension to extract user IDs
- Results in list like: `[2, 5, 7, 13]`

**Database Query:**
```sql
SELECT users.id
FROM users
JOIN follows ON follows.user_being_followed_id = users.id
WHERE follows.user_following_id = ?  -- g.user.id
```

### Step 2: Add Current User's ID

```python
following_ids.append(g.user.id)
```

**Why?**
- Users want to see their own messages in their feed
- Standard social media behavior
- Without this, user's own messages would be hidden

**Result:**
- If user ID is 1, following_ids becomes: `[2, 5, 7, 13, 1]`

### Step 3: Filter Messages

```python
messages = (Message
            .query
            .filter(Message.user_id.in_(following_ids))
            .order_by(Message.timestamp.desc())
            .limit(100)
            .all())
```

**Query Breakdown:**

| Operation | Purpose | SQL Equivalent |
|-----------|---------|----------------|
| `Message.query` | Start query | `SELECT * FROM messages` |
| `.filter(Message.user_id.in_(following_ids))` | Filter by followed users | `WHERE user_id IN (1,2,5,7,13)` |
| `.order_by(Message.timestamp.desc())` | Newest first | `ORDER BY timestamp DESC` |
| `.limit(100)` | Max 100 messages | `LIMIT 100` |
| `.all()` | Execute query | Returns list of Message objects |

**Generated SQL:**
```sql
SELECT messages.id, messages.text, messages.timestamp, messages.user_id
FROM messages
WHERE messages.user_id IN (1, 2, 5, 7, 13)
ORDER BY messages.timestamp DESC
LIMIT 100
```

---

## Flow Diagram

```
User visits homepage (/)
         ↓
Check if user is logged in
    ↓              ↓
   No             Yes
    ↓              ↓
Show home-     Get user's following list
anon.html      (g.user.following)
                   ↓
            Extract user IDs into list
                   ↓
            Add current user's ID to list
                   ↓
            Query messages WHERE user_id IN (list)
                   ↓
            Order by timestamp DESC
                   ↓
            Limit to 100 messages
                   ↓
            Render home.html with messages
```

---

## User Experience

### Scenario 1: New User (Following Nobody)

**User Profile:**
- User ID: 10
- Following: 0 users
- Following IDs: `[10]` (only themselves)

**Feed Content:**
- Only their own messages
- Empty feed if they haven't posted yet
- Encourages them to follow other users

**SQL Query:**
```sql
WHERE user_id IN (10)
```

### Scenario 2: Active User

**User Profile:**
- User ID: 5
- Following: 10 users (IDs: 1, 3, 7, 9, 11, 15, 20, 22, 25, 30)
- Following IDs: `[1, 3, 7, 9, 11, 15, 20, 22, 25, 30, 5]`

**Feed Content:**
- Messages from all 10 followed users
- Their own messages
- Up to 100 most recent messages total
- Sorted by timestamp (newest first)

**SQL Query:**
```sql
WHERE user_id IN (1, 3, 7, 9, 11, 15, 20, 22, 25, 30, 5)
```

### Scenario 3: Power User

**User Profile:**
- User ID: 1
- Following: 500 users
- Following IDs: `[list of 500 IDs + 1]`

**Feed Content:**
- Messages from 500+ users
- Very active feed
- Still limited to 100 most recent
- Newest content appears at top

**Note:** SQL `IN` clause can handle large lists efficiently with proper indexing.

---

## Performance Considerations

### List Comprehension

```python
following_ids = [user.id for user in g.user.following]
```

**Efficiency:**
- ✅ Simple and readable
- ✅ Pythonic approach
- ⚠️ Loads all followed user objects into memory

**Database Queries:**
1. First query loads user's following relationships
2. No additional queries needed (users already loaded)

### Alternative: Subquery Approach

For better performance with large following lists:

```python
from sqlalchemy import and_

# Subquery approach - more efficient
following_subquery = (
    db.session.query(Follows.user_being_followed_id)
    .filter(Follows.user_following_id == g.user.id)
    .subquery()
)

messages = (Message
            .query
            .filter(
                or_(
                    Message.user_id.in_(following_subquery),
                    Message.user_id == g.user.id
                )
            )
            .order_by(Message.timestamp.desc())
            .limit(100)
            .all())
```

**Benefits:**
- Single database query
- No Python list building
- More efficient for large following lists

**Generated SQL:**
```sql
SELECT messages.*
FROM messages
WHERE messages.user_id IN (
    SELECT user_being_followed_id
    FROM follows
    WHERE user_following_id = 5
) OR messages.user_id = 5
ORDER BY messages.timestamp DESC
LIMIT 100
```

### Current Implementation Analysis

**Time Complexity:**
- Building following_ids list: O(n) where n = number of followed users
- SQL IN clause: O(log m) where m = total messages (with index)
- Overall: Acceptable for typical use cases

**Space Complexity:**
- List of following IDs: O(n)
- Query results: O(100) (limited)

**When to Optimize:**
- If users typically follow 1000+ users
- If experiencing slow page loads
- If database is under heavy load

### Database Indexing

**Critical Indexes:**

```sql
-- Index on user_id for fast filtering
CREATE INDEX idx_messages_user_id ON messages(user_id);

-- Index on timestamp for fast ordering
CREATE INDEX idx_messages_timestamp ON messages(timestamp DESC);

-- Composite index (optimal)
CREATE INDEX idx_messages_user_timestamp ON messages(user_id, timestamp DESC);
```

**Impact:**
- Without indexes: Full table scan (slow)
- With indexes: Index seek (fast)
- Dramatic performance difference with large datasets

---

## Edge Cases

### Edge Case 1: User Follows Nobody

**Scenario:**
- User just signed up
- Hasn't followed anyone yet
- `following_ids = [user_id]`

**Result:**
- Feed shows only their own messages
- Empty feed if they haven't posted
- **Good UX:** Encourages following others

### Edge Case 2: User Follows Everyone

**Scenario:**
- User follows all 10,000 users
- `following_ids = [1, 2, 3, ..., 10000, user_id]`

**Result:**
- Very long IN clause
- Feed shows messages from everyone
- Same as old behavior but less efficient
- **Consider:** Following limit or pagination

### Edge Case 3: Circular Following

**Scenario:**
- Alice follows Bob
- Bob follows Alice
- Both see each other's messages

**Result:**
- ✅ Works correctly
- Each user has other in their following list
- No infinite loops or issues

### Edge Case 4: Unfollowing

**Scenario:**
- User follows Bob
- User views homepage (sees Bob's messages)
- User unfollows Bob
- User refreshes homepage

**Result:**
- ✅ Bob's messages disappear immediately
- Following list is queried fresh each time
- No caching issues

### Edge Case 5: Deleted User Messages

**Scenario:**
- User follows Bob (ID: 5)
- Bob's account is deleted (CASCADE deletes messages)
- `following_ids = [..., 5, ...]`

**Result:**
- ✅ No messages from Bob (already deleted)
- No errors (IN clause simply finds no matches)
- Works correctly due to CASCADE delete

---

## Testing Checklist

### Functional Testing

- [ ] Logged-out users see home-anon.html
- [ ] Logged-in users see home.html
- [ ] Feed shows user's own messages
- [ ] Feed shows followed users' messages
- [ ] Feed does NOT show unfollowed users' messages
- [ ] Feed shows max 100 messages
- [ ] Messages are sorted newest first
- [ ] Following a new user adds their messages to feed
- [ ] Unfollowing a user removes their messages from feed

### Feed Content Verification

**Test Setup:**
1. Create User A (test user)
2. Create User B, C, D (other users)
3. Create messages for all users
4. User A follows B and C (not D)

**Expected Results:**
- [ ] Feed shows User A's messages ✓
- [ ] Feed shows User B's messages ✓
- [ ] Feed shows User C's messages ✓
- [ ] Feed does NOT show User D's messages ✓

### Performance Testing

- [ ] Page loads in < 1 second with 10 following
- [ ] Page loads in < 2 seconds with 100 following
- [ ] No N+1 query issues
- [ ] Database indexes are used
- [ ] Acceptable performance with 1000 following

### Edge Case Testing

- [ ] User with no following sees only own messages
- [ ] User with no messages and no following sees empty feed
- [ ] Unfollowing immediately updates feed
- [ ] Following immediately updates feed
- [ ] Deleted messages don't appear

---

## Database Query Analysis

### Query Efficiency

**Before Fix:**
```python
Message.query.order_by(Message.timestamp.desc()).limit(100).all()
```

**Generated SQL:**
```sql
SELECT * FROM messages
ORDER BY timestamp DESC
LIMIT 100
```

**Characteristics:**
- Simple query
- Fast execution
- BUT: Returns wrong data (all messages)

**After Fix:**
```python
Message.query.filter(Message.user_id.in_(following_ids))
             .order_by(Message.timestamp.desc()).limit(100).all()
```

**Generated SQL:**
```sql
SELECT * FROM messages
WHERE user_id IN (1, 2, 3, 5, 7)
ORDER BY timestamp DESC
LIMIT 100
```

**Characteristics:**
- Slightly more complex
- Still fast with proper indexes
- Returns correct data (filtered by following)

### Query Plan Analysis

**With Proper Indexes:**
```
Limit (100 rows)
  -> Index Scan using idx_messages_user_timestamp
     Filter: user_id IN (1,2,3,5,7)
     Order: timestamp DESC
```

**Without Indexes:**
```
Limit (100 rows)
  -> Sort (timestamp DESC)
    -> Seq Scan on messages
       Filter: user_id IN (1,2,3,5,7)
```

**Recommendation:** Ensure indexes exist for optimal performance.

---

## Security Considerations

### No Security Issues Introduced

The fix doesn't introduce security vulnerabilities:

✅ **Authorization:** User can only see public messages  
✅ **Data Exposure:** No private data revealed  
✅ **SQL Injection:** Protected by SQLAlchemy parameterization  
✅ **Access Control:** Following relationships properly enforced  

### Privacy Implications

**What Users See:**
- ✅ Own messages (appropriate)
- ✅ Messages from users they chose to follow (appropriate)
- ✅ No messages from users they don't follow (correct)

**What Users Don't See:**
- ✅ Messages from private accounts (if implemented)
- ✅ Deleted messages
- ✅ Messages from blocked users (if implemented)

---

## Comparison with Other Social Media

### Twitter/X Feed Model

**Similar to Warbler:**
- Shows tweets from followed users
- Shows own tweets
- Reverse chronological order
- Limited number of recent tweets

**Differences:**
- Twitter uses complex algorithm
- Twitter includes promoted tweets
- Twitter has "Top Tweets" vs "Latest Tweets"

### Instagram Feed Model

**Similar:**
- Shows posts from followed users
- Includes own posts

**Differences:**
- Algorithm-based ranking
- Includes suggested posts
- Stories feature

### Warbler Implementation

**Approach:**
- ✅ Simple reverse chronological
- ✅ No algorithm (democratic)
- ✅ No ads or promoted content
- ✅ Pure following-based feed
- ✅ Transparent and predictable

---

## User Expectations

### What Users Expect

When users visit their homepage, they expect to see:

1. **Own Content** ✅
   - Their own messages appear in feed
   - Can see their own posting activity

2. **Followed Content** ✅
   - Messages from users they follow
   - Chronological order (newest first)

3. **No Unfollowed Content** ✅
   - Should NOT see messages from strangers
   - Should NOT see all public content

4. **Fresh Content** ✅
   - Most recent 100 messages
   - Updates when refreshed

5. **Fast Loading** ✅
   - Page loads quickly
   - No long waits

**Result:** The fix meets all user expectations.

---

## Related Features

### Following System

**Route:** `POST /users/follow/<follow_id>`

```python
@app.route('/users/follow/<int:follow_id>', methods=['POST'])
def add_follow(follow_id):
    """Add a follow for the currently-logged-in user."""
    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")

    followed_user = User.query.get_or_404(follow_id)
    g.user.following.append(followed_user)
    db.session.commit()

    return redirect(f"/users/{g.user.id}/following")
```

**Impact on Homepage:**
- Immediately adds user to following list
- Next homepage visit shows their messages
- Seamless integration

### Unfollowing System

**Route:** `POST /users/stop-following/<follow_id>`

```python
@app.route('/users/stop-following/<int:follow_id>', methods=['POST'])
def stop_following(follow_id):
    """Have currently-logged-in-user stop following this user."""
    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")

    followed_user = User.query.get(follow_id)
    g.user.following.remove(followed_user)
    db.session.commit()

    return redirect(f"/users/{g.user.id}/following")
```

**Impact on Homepage:**
- Immediately removes user from following list
- Next homepage visit hides their messages
- Seamless integration

---

## Future Enhancements

### Possible Improvements

1. **Load More / Pagination**
   - Show 20 messages initially
   - "Load More" button for next 20
   - Infinite scroll option

2. **Filtering Options**
   - Filter by user
   - Filter by date range
   - Filter by keyword

3. **Feed Preferences**
   - Algorithm vs chronological toggle
   - Hide reposts option
   - Mute specific users

4. **Real-time Updates**
   - WebSocket integration
   - Live feed updates
   - Notification of new messages

5. **Feed Analytics**
   - Show feed statistics
   - "You've caught up!" message
   - Last visit timestamp

### Example: Pagination Implementation

```python
@app.route('/')
def homepage():
    """Show homepage with pagination."""
    
    if g.user:
        page = request.args.get('page', 1, type=int)
        per_page = 20
        
        following_ids = [user.id for user in g.user.following]
        following_ids.append(g.user.id)
        
        messages = (Message
                    .query
                    .filter(Message.user_id.in_(following_ids))
                    .order_by(Message.timestamp.desc())
                    .paginate(page=page, per_page=per_page))
        
        return render_template('home.html', messages=messages)
    else:
        return render_template('home-anon.html')
```

---

## Troubleshooting

### Issue 1: Feed Shows All Messages

**Symptoms:**
- User sees messages from users they don't follow
- Feed identical for all users

**Possible Causes:**
1. Code not updated properly
2. Old code still running (restart server)
3. Caching issue

**Debug Steps:**
```python
# In route, add debug print
print(f"Following IDs: {following_ids}")
print(f"Message count: {len(messages)}")
for msg in messages[:5]:
    print(f"Message from user {msg.user_id}")
```

**Solution:**
- Verify code changes saved
- Restart Flask server
- Clear browser cache

### Issue 2: Feed Empty for Active User

**Symptoms:**
- User follows many people
- Feed is empty
- Should have messages

**Possible Causes:**
1. Following list not loading properly
2. No messages from followed users
3. Database issue

**Debug Steps:**
```python
# Check following list
print(f"Following count: {len(g.user.following)}")
print(f"Following IDs: {[u.id for u in g.user.following]}")

# Check if messages exist
all_messages = Message.query.filter(
    Message.user_id.in_(following_ids)
).count()
print(f"Total matching messages: {all_messages}")
```

**Solution:**
- Verify following relationships in database
- Check if followed users have posted
- Verify database constraints

### Issue 3: Own Messages Not Appearing

**Symptoms:**
- User's own messages missing from feed
- Only followed users' messages show

**Cause:**
- Forgot to append own user ID to following_ids

**Solution:**
```python
# Ensure this line is present
following_ids.append(g.user.id)
```

### Issue 4: Performance Slow

**Symptoms:**
- Homepage takes 5+ seconds to load
- Database queries slow

**Possible Causes:**
1. No indexes on messages table
2. Following too many users
3. Large message dataset

**Debug Steps:**
```python
import time

start = time.time()
following_ids = [user.id for user in g.user.following]
print(f"Building list took: {time.time() - start}")

start = time.time()
messages = Message.query.filter(...).all()
print(f"Query took: {time.time() - start}")
```

**Solutions:**
- Add database indexes
- Implement pagination
- Consider caching
- Use subquery approach

---

## Summary

The homepage feed has been successfully fixed to show a personalized feed:

✅ **Shows followed users' messages** - Core social network behavior  
✅ **Shows user's own messages** - See your own activity  
✅ **Filters out unfollowed users** - No spam or irrelevant content  
✅ **Maintains chronological order** - Newest first  
✅ **Limits to 100 messages** - Prevents overload  
✅ **Efficient database queries** - Good performance  
✅ **Matches documentation** - Code matches docstring  

The fix transforms Warbler from showing a global feed to providing a personalized, following-based feed that matches standard social media expectations.

---

## Before/After Comparison

### Before Fix

```python
# Shows ALL messages from ALL users
messages = (Message
            .query
            .order_by(Message.timestamp.desc())
            .limit(100)
            .all())
```

**Result:** Everyone sees the same feed

### After Fix

```python
# Shows messages from followed users + self
following_ids = [user.id for user in g.user.following]
following_ids.append(g.user.id)

messages = (Message
            .query
            .filter(Message.user_id.in_(following_ids))
            .order_by(Message.timestamp.desc())
            .limit(100)
            .all())
```

**Result:** Each user sees a personalized feed

---

## References

- [SQLAlchemy IN Operator](https://docs.sqlalchemy.org/en/14/core/sqlelement.html#sqlalchemy.sql.expression.ColumnElement.in_)
- [Flask-SQLAlchemy Querying](https://flask-sqlalchemy.palletsprojects.com/en/2.x/queries/)
- [Python List Comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions)
- [Database Indexing Best Practices](https://use-the-index-luke.com/)