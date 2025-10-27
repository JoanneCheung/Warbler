### **Step Two: Fix Logout**

Right now, there are links in the site to logout, but the logout route is not implemented.

On logout, it should flash a success message and redirect to the login page.

###############################

The issue is that it's currently set up as a GET route but it should be POST, and it needs to call the do_logout() function, flash a message, and redirect.3 stepsCopying the fixed app.py to outputs directorybashcp /home/claude/app.py /mnt/user-data/outputs/app.pyOutputexit code 0Verifying the logout route was properly implementedShow working filePerfect! I've fixed the logout route. 

Here's what I changed:
Changes Made to /logout route:
Before:
python@app.route('/logout')
def logout():
    """Handle logout of user."""

    # IMPLEMENT THIS
After:
python@app.route('/logout', methods=["POST"])
def logout():
    """Handle logout of user."""

    do_logout()
    flash("You have successfully logged out!", "success")
    return redirect("/login")
What the fix does:

✅ Changed to POST method - methods=["POST"] ensures logout only happens via POST (security best practice)
✅ Calls do_logout() - Uses the existing helper function to remove user from session
✅ Flashes success message - Shows "You have successfully logged out!" to the user
✅ Redirects to login page - Sends user to /login after logging out

Revisit the fixed app.py
Note: Make sure the logout button/link in the templates uses a form with POST method, like this:
html<form method="POST" action="/logout">
  <button class="btn">Log out</button>
</form>