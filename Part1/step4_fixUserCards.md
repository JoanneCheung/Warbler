### **Step Four: Fix User Cards**

On the followers, following, and list-users pages, the user cards need to show the bio for the users. Add this.

##################################
Changes Made
1. Followers Page (followers.html)
Before:
html<p class="card-bio">BIO HERE</p>
After:
html{% if follower.bio %}
  <p class="card-bio">{{ follower.bio }}</p>
{% endif %}
2. Following Page (following.html)
Before:
html<p class="card-bio">BIO HERE</p>
After:
html{% if followed_user.bio %}
  <p class="card-bio">{{ followed_user.bio }}</p>
{% endif %}
3. User List Page (index.html)
Bio fix:
html{% if user.bio %}
  <p class="card-bio">{{ user.bio }}</p>
{% endif %}
BONUS - Critical Bug Fix:
Fixed malformed form tag that was breaking the unfollow button:
Before (BROKEN):
html<form method="POST">
      action="/users/stop-following/{{ user.id }}">
After (FIXED):
html<form method="POST"
      action="/users/stop-following/{{ user.id }}">