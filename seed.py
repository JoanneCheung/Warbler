"""Seed database with sample data."""

from app import app, db
from models import User, Message, Follows

# Create application context
with app.app_context():
    # Drop all tables and recreate
    db.drop_all()
    db.create_all()

    # Create sample users
    u1 = User.signup(
        username="testuser",
        email="test@test.com",
        password="testuser",
        image_url=None
    )

    u2 = User.signup(
        username="abc",
        email="abc@test.com",
        password="password",
        image_url=None
    )

    u3 = User.signup(
        username="efg",
        email="efg@test.com",
        password="password",
        image_url=None
    )

    u4 = User.signup(
        username="hij",
        email="hij@test.com",
        password="password",
        image_url=None
    )

    u5 = User.signup(
        username="testing",
        email="testing@test.com",
        password="secret",
        image_url=None
    )

    db.session.commit()

    # Create some sample messages
    m1 = Message(
        text="Hello, this is my first warble!",
        user_id=u1.id
    )

    m2 = Message(
        text="Just another day in the life of a warbler.",
        user_id=u1.id
    )

    m3 = Message(
        text="Python is awesome! #coding",
        user_id=u2.id
    )

    m4 = Message(
        text="Learning Flask has been a great experience.",
        user_id=u2.id
    )

    m5 = Message(
        text="Testing out this new Twitter clone.",
        user_id=u3.id
    )

    m6 = Message(
        text="Building web apps is fun!",
        user_id=u3.id
    )

    m7 = Message(
        text="Anyone else love PostgreSQL?",
        user_id=u4.id
    )

    m8 = Message(
        text="SQLAlchemy makes database work so much easier.",
        user_id=u4.id
    )

    m9 = Message(
        text="This is a test message.",
        user_id=u5.id
    )

    m10 = Message(
        text="Warbler is going to be great!",
        user_id=u5.id
    )

    db.session.add_all([m1, m2, m3, m4, m5, m6, m7, m8, m9, m10])
    db.session.commit()

    # Create some following relationships
    u1.following.append(u2)
    u1.following.append(u3)
    u2.following.append(u1)
    u2.following.append(u4)
    u3.following.append(u2)
    u4.following.append(u3)
    u4.following.append(u5)
    u5.following.append(u1)

    db.session.commit()

    # Create some likes (if Likes model exists)
    try:
        u1.likes.append(m3)
        u1.likes.append(m5)
        u2.likes.append(m1)
        u2.likes.append(m6)
        u3.likes.append(m3)
        u3.likes.append(m7)
        db.session.commit()
    except:
        pass  # Likes model might not exist yet

    print("Database seeded successfully!")
    print("\nSample users created:")
    print("  testuser (password: testuser)")
    print("  abc (password: password)")
    print("  efg (password: password)")
    print("  hij (password: password)")
    print("  testing (password: secret)")
    print("\nYou can now run: python app.py")