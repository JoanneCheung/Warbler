### **Step Five: Profile Edit**

There are buttons throughout the site for editing your profile, but this is unimplemented.

- It should ensure a user is logged on (you can see how this is done in other routes)
- It should show a form with the following:
    - username
    - email
    - image_url
    - header_image_url
    - bio
    - password *[see below]*
- It should check that that password is the valid password for the user—if not, it should flash an error and return to the homepage.
- It should edit the user for all of these fields *except* password (ie, this is not an area where users can change their passwords–the password is only for checking if it is the current correct password.
- On success, it should redirect to the user detail page.

#####################################

Summary of Changes
1. Added UserEditForm to forms.py
pythonclass UserEditForm(FlaskForm):
    """Form for editing user profile."""

    username = StringField('Username', validators=[DataRequired()])
    email = StringField('E-mail', validators=[DataRequired(), Email()])
    image_url = StringField('(Optional) Image URL')
    header_image_url = StringField('(Optional) Header Image URL')
    bio = TextAreaField('(Optional) Bio')
    password = PasswordField('Password', validators=[Length(min=6)])
Fields included:

✅ username (required)
✅ email (required, validated)
✅ image_url (optional)
✅ header_image_url (optional)
✅ bio (optional)
✅ password (required for verification)

2. Implemented /users/profile Route in app.py
python@app.route('/users/profile', methods=["GET", "POST"])
def profile():
    """Update profile for current user."""

    if not g.user:
        flash("Access unauthorized.", "danger")
        return redirect("/")

    form = UserEditForm(obj=g.user)

    if form.validate_on_submit():
        # Verify password
        if User.authenticate(g.user.username, form.password.data):
            g.user.username = form.username.data
            g.user.email = form.email.data
            g.user.image_url = form.image_url.data or "/static/images/default-pic.png"
            g.user.header_image_url = form.header_image_url.data or "/static/images/warbler-hero.jpg"
            g.user.bio = form.bio.data

            db.session.commit()
            return redirect(f"/users/{g.user.id}")
        
        flash("Invalid password.", "danger")

    return render_template('users/edit.html', form=form, user_id=g.user.id)
Key Features Implemented:
✅ Authentication Check - Only logged-in users can access
✅ Form Pre-fill - Uses obj=g.user to populate current data
✅ Password Verification - Uses User.authenticate() to verify password
✅ Error Handling - Flashes error if password is wrong
✅ Field Updates - Updates all fields except password
✅ Default Images - Falls back to defaults if URLs are empty
✅ Success Redirect - Redirects to user profile page on success