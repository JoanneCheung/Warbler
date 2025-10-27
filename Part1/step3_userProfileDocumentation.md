# User Profile Enhancement - Documentation

## Overview

This document details the enhancements made to the user profile page (`users/detail.html`) to display previously missing user information: location, bio, and header image.

---

## Implementation Summary

### File Modified

**File:** `users/detail.html`  
**Lines Modified:** 5, 60-66

### Changes Made

1. ✅ **Header Image** - Added as background to the hero section
2. ✅ **User Bio** - Displays user's biography if available
3. ✅ **User Location** - Displays user's location if available

---

## Technical Details

### Change #1: Header Image Background

**Before:**
```html
<div id="warbler-hero" class="full-width"></div>
```

**After:**
```html
<div id="warbler-hero" class="full-width" style="background-image: url('{{ user.header_image_url }}');"></div>
```

**Implementation Notes:**
- Uses inline CSS `style` attribute for dynamic background image
- Retrieves image URL from `user.header_image_url` model field
- Default value from model: `"/static/images/warbler-hero.jpg"`
- Background is applied to the full-width hero section at the top of the profile

**CSS Considerations:**

The `#warbler-hero` element should have the following CSS properties (typically in your stylesheet):

```css
#warbler-hero {
  height: 350px;
  background-size: cover;
  background-position: center;
}
```

This ensures the header image:
- Has appropriate height
- Covers the entire area
- Centers properly regardless of image dimensions

---

### Change #2: User Bio Display

**Before:**
```html
<p>BIO HERE</p>
```

**After:**
```html
{% if user.bio %}
  <p>{{ user.bio }}</p>
{% endif %}
```

**Implementation Notes:**
- Conditionally displays bio only if it exists (not null/empty)
- Uses Jinja2 `{% if %}` template conditional
- Prevents empty `<p>` tags when user has no bio
- Bio text is rendered as plain text (automatically escaped by Jinja2)

**Model Field:**
- Field name: `user.bio`
- Type: `db.Text` (nullable, can be empty)
- Location: `models.py` User class

---

### Change #3: User Location Display

**Before:**
```html
<p class="user-location"><span class="fa fa-map-marker"></span>LOCATION HERE</p>
```

**After:**
```html
{% if user.location %}
  <p class="user-location"><span class="fa fa-map-marker"></span> {{ user.location }}</p>
{% endif %}
```

**Implementation Notes:**
- Conditionally displays location only if it exists (not null/empty)
- Includes Font Awesome map marker icon for visual enhancement
- Added space between icon and location text for better readability
- Prevents empty location display when user has no location set

**Model Field:**
- Field name: `user.location`
- Type: `db.Text` (nullable, can be empty)
- Location: `models.py` User class

---

## Complete Template Structure

### Layout Hierarchy

```
base.html
└── users/detail.html (profile header with stats and sidebar)
    └── users/show.html (user's messages)
```

### Key Sections

```html
<!-- 1. Header Image Background (full width) -->
<div id="warbler-hero" style="background-image: url('...');">

<!-- 2. Profile Avatar (overlays header) -->
<img src="..." id="profile-avatar">

<!-- 3. Stats Bar (messages, following, followers, likes) -->
<ul class="user-stats">

<!-- 4. User Info Sidebar -->
<div class="col-sm-3">
  <h4>@username</h4>
  <p>bio</p>
  <p class="user-location">location</p>
</div>

<!-- 5. Content Area (messages, etc.) -->
{% block user_details %}
```

---

## User Model Reference

### Relevant Fields

From `models.py`:

```python
class User(db.Model):
    """User in the system."""
    
    # ... other fields ...
    
    image_url = db.Column(
        db.Text,
        default="/static/images/default-pic.png",
    )
    
    header_image_url = db.Column(
        db.Text,
        default="/static/images/warbler-hero.jpg"
    )
    
    bio = db.Column(
        db.Text,
    )
    
    location = db.Column(
        db.Text,
    )
```

**Field Properties:**

| Field | Type | Nullable | Default | Purpose |
|-------|------|----------|---------|---------|
| `image_url` | Text | Yes | default-pic.png | Profile avatar |
| `header_image_url` | Text | Yes | warbler-hero.jpg | Profile header background |
| `bio` | Text | Yes | None | User biography |
| `location` | Text | Yes | None | User location |

---

## Visual Example

### Before Fix

```
┌─────────────────────────────────────┐
│  [Empty Gray Header]                │
│                                     │
└─────────────────────────────────────┘
     [Profile Avatar]

@username
BIO HERE
📍 LOCATION HERE
```

### After Fix

```
┌─────────────────────────────────────┐
│  [Beautiful Header Image]           │
│  (user's custom header background)  │
└─────────────────────────────────────┘
     [Profile Avatar]

@username
Software developer passionate about
building web applications.

📍 San Francisco, CA
```

---

## Conditional Rendering Logic

### Why Use Conditionals?

The template uses `{% if %}` conditionals to handle cases where users haven't set bio or location:

**Without Conditionals (Bad):**
```html
<p></p>  <!-- Empty bio paragraph -->
<p class="user-location"><span class="fa fa-map-marker"></span> </p>  <!-- Empty location -->
```

**With Conditionals (Good):**
```html
<!-- Nothing renders if fields are empty -->
```

### Benefits:
1. **Cleaner HTML** - No empty tags in output
2. **Better UX** - No visual clutter from empty fields
3. **Semantic HTML** - Only meaningful content is rendered
4. **Accessibility** - Screen readers skip empty elements

---

## Testing Checklist

### Visual Testing

- [ ] Header image displays correctly at top of profile
- [ ] Header image covers full width
- [ ] Header image maintains aspect ratio
- [ ] Profile avatar overlays header properly
- [ ] Bio displays when user has bio text
- [ ] Bio does not display when user has no bio
- [ ] Location displays with map marker icon when user has location
- [ ] Location does not display when user has no location
- [ ] Layout is responsive on mobile devices

### Edge Cases

- [ ] Test with very long bio (multiple paragraphs)
- [ ] Test with very long location name
- [ ] Test with special characters in bio/location
- [ ] Test with HTML/script in bio (should be escaped)
- [ ] Test with null/empty bio
- [ ] Test with null/empty location
- [ ] Test with default header image
- [ ] Test with custom header image
- [ ] Test with missing/broken header image URL

### Browser Testing

- [ ] Chrome/Edge
- [ ] Firefox
- [ ] Safari
- [ ] Mobile browsers

---

## Route Context

### Relevant Route

**File:** `app.py`  
**Line:** ~148-160

```python
@app.route('/users/<int:user_id>')
def users_show(user_id):
    """Show user profile."""

    user = User.query.get_or_404(user_id)

    messages = (Message
                .query
                .filter(Message.user_id == user_id)
                .order_by(Message.timestamp.desc())
                .limit(100)
                .all())
    return render_template('users/show.html', user=user, messages=messages)
```

**Template Chain:**
1. Route renders `users/show.html`
2. `show.html` extends `users/detail.html`
3. `detail.html` extends `base.html`

---

## CSS Styling Guide

### Recommended Styles

```css
/* Header Image */
#warbler-hero {
  height: 350px;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
}

/* Profile Avatar */
#profile-avatar {
  width: 200px;
  height: 200px;
  border-radius: 50%;
  border: 5px solid #fff;
  margin-top: -100px;  /* Overlaps header */
  position: relative;
  z-index: 10;
}

/* User Bio */
.col-sm-3 p {
  margin-bottom: 15px;
  line-height: 1.5;
}

/* Location */
.user-location {
  color: #666;
  font-size: 14px;
}

.user-location .fa-map-marker {
  margin-right: 5px;
  color: #999;
}
```

---

## Security Considerations

### XSS Prevention

All user-generated content (bio, location) is automatically escaped by Jinja2:

```html
<!-- User input: <script>alert('XSS')</script> -->
<!-- Rendered as: &lt;script&gt;alert('XSS')&lt;/script&gt; -->
```

**Safe by default** - No additional escaping needed.

### URL Validation

Header image URLs come from the database. Consider validating URLs to prevent:
- JavaScript URLs: `javascript:alert('XSS')`
- Data URIs with scripts: `data:text/html,<script>...`

**Recommendation:** Validate image URLs on upload/update.

---

## Future Enhancements

### Possible Improvements

1. **Rich Text Bio**: Support Markdown or limited HTML in bio
2. **Bio Length Limit**: Show "read more" for long bios
3. **Location Autocomplete**: Use Google Places API for location input
4. **Header Image Upload**: Allow users to upload custom header images
5. **Default Header Options**: Provide gallery of default header images
6. **Bio Preview**: Show bio preview when editing profile
7. **Location Verification**: Verify location exists using geocoding API
8. **Privacy Settings**: Allow users to hide bio/location from certain users

### Example: Markdown Bio Support

```html
{% if user.bio %}
  <div class="user-bio">
    {{ user.bio | markdown | safe }}
  </div>
{% endif %}
```

---

## Troubleshooting

### Common Issues

#### Issue: Header Image Not Displaying

**Symptoms:**
- Empty space where header should be
- Gray background instead of image

**Possible Causes:**
1. Image URL is broken/invalid
2. CSS height not set on `#warbler-hero`
3. Image file doesn't exist at specified path

**Solutions:**
```css
/* Ensure CSS is set */
#warbler-hero {
  height: 350px;
  background-size: cover;
}
```

```python
# Check image URL in database
user = User.query.get(1)
print(user.header_image_url)
```

#### Issue: Bio/Location Always Shows

**Symptoms:**
- Empty bio/location sections visible
- Blank paragraphs or icon with no text

**Cause:**
- Database fields contain empty strings instead of NULL
- Jinja2 treats empty string as truthy

**Solution:**
```html
<!-- More robust check -->
{% if user.bio and user.bio.strip() %}
  <p>{{ user.bio }}</p>
{% endif %}
```

#### Issue: Special Characters Display Incorrectly

**Symptoms:**
- Accented characters show as �
- Emoji don't display

**Cause:**
- Database charset not UTF-8

**Solution:**
```python
# PostgreSQL - check database encoding
# Should be UTF8
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql:///warbler?client_encoding=utf8'
```

---

## Accessibility Improvements

### Current Implementation

- ✅ Semantic HTML structure
- ✅ Alt text on profile avatar
- ✅ Icon with text label (map marker + location)

### Recommended Enhancements

```html
<!-- Add ARIA label for header image -->
<div id="warbler-hero" 
     class="full-width" 
     style="background-image: url('{{ user.header_image_url }}');"
     role="img"
     aria-label="Profile header image for {{ user.username }}">
</div>

<!-- Add screen reader text for icon -->
<p class="user-location">
  <span class="fa fa-map-marker" aria-hidden="true"></span>
  <span class="sr-only">Location:</span>
  {{ user.location }}
</p>
```

---

## Related Files

### Files Modified
- `users/detail.html` - Main user profile template

### Related Templates
- `users/show.html` - User messages (extends detail.html)
- `users/following.html` - Following list (extends detail.html)
- `users/followers.html` - Followers list (extends detail.html)
- `base.html` - Base template (extended by detail.html)

### Related Routes
- `GET /users/<user_id>` - Display user profile
- `GET /users/profile` - Edit profile (not yet implemented)
- `POST /users/delete` - Delete user

### Related Models
- `User` - User model with bio, location, header_image_url fields

---

## Change Summary

| Element | Status | Implementation |
|---------|--------|----------------|
| Header Image | ✅ Fixed | Inline CSS background-image |
| User Bio | ✅ Fixed | Conditional Jinja2 template |
| User Location | ✅ Fixed | Conditional Jinja2 template |

---

## Testing with Sample Data

### SQL Test Data

```sql
-- Create test user with full profile
INSERT INTO users (username, email, password, bio, location, header_image_url)
VALUES (
  'testuser',
  'test@example.com',
  'hashed_password_here',
  'Full-stack developer with a passion for clean code and great UX. Love Python, JavaScript, and building things that matter.',
  'San Francisco, CA',
  '/static/images/custom-header.jpg'
);

-- Create test user with minimal profile
INSERT INTO users (username, email, password, bio, location, header_image_url)
VALUES (
  'minimaluser',
  'minimal@example.com',
  'hashed_password_here',
  NULL,
  NULL,
  '/static/images/warbler-hero.jpg'
);
```

### Expected Results

**Full Profile User:**
- Header image displays custom image
- Bio paragraph appears with full text
- Location appears with map marker icon

**Minimal Profile User:**
- Header image displays default warbler-hero.jpg
- No bio paragraph (conditional renders nothing)
- No location section (conditional renders nothing)

---

## Conclusion

The user profile page has been successfully enhanced to display all user information fields. The implementation uses conditional rendering to gracefully handle missing data, provides proper styling for the header image, and maintains clean, semantic HTML structure.

All three required elements are now functional:
- ✅ Header image as background
- ✅ User bio display
- ✅ User location display

---

## References

- [Jinja2 Template Documentation](https://jinja.palletsprojects.com/)
- [Bootstrap CSS Framework](https://getbootstrap.com/)
- [Font Awesome Icons](https://fontawesome.com/)
- [Flask Template Rendering](https://flask.palletsprojects.com/en/2.3.x/quickstart/#rendering-templates)