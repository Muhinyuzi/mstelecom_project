"""
This file (test_users.py) contains the functional tests for the users blueprint.
These tests use GETs and POSTs to different URLs to check for the proper behavior
of the users blueprint.
"""


def test_login_page(test_client):
    response = test_client.get("/login")
    assert response.status_code == 200
    assert b"Need an account?" in response.data
    assert b"Signup!!" in response.data
    assert b"Forgot your password?" in response.data
    assert b"Reset!!" in response.data


def test_valid_login_logout(test_client, init_database):
    response = test_client.post(
        "/login",
        data=dict(email="claude@example.com", password="FlaskIsAwesome"),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Thanks for logging in, claude@example.com" in response.data
    response = test_client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Goodbye!" in response.data


def test_invalid_login(test_client, init_database):
    response = test_client.post(
        "/login",
        data=dict(email="claude@example.com", password="FlaskIsNotAwesome"),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"ERROR! Incorrect login credentials." in response.data
    assert b"Logout" not in response.data


def test_valid_registration(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="mujecla@example.com", password="FlaskIsGreat", confirm="FlaskIsGreat"
        ),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert (
        b"Thanks for registering!  Please check your email to confirm your email address."
        in response.data
    )
    response = test_client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Need an account?" in response.data
    assert b"Signup!!" in response.data
    assert b"Forgot your password?" in response.data
    assert b"Reset!!" in response.data


def test_invalid_registration(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude007@example.com",
            password="FlaskIsGreat",
            confirm="FlskIsGreat",
        ),  # Does NOT match!
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Thanks for registering, claude007@example.com!" not in response.data
    assert b"Welcome claude007@example.com!" not in response.data
    assert b"[This field is required.]" not in response.data
    assert b"Logout" not in response.data
    assert b"Register" in response.data


def test_duplicate_email_user_registration_error(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude007@example.com",
            password="FlaskIsGreat",
            confirm="FlaskIsGreat",
        ),
        follow_redirects=True,
    )
    assert response.status_code == 200
    response = test_client.post(
        "/register",
        data=dict(
            email="claude007@example.com",
            password="FlaskIs2Great",
            confirm="FlaskIs2Great",
        ),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"ERROR! Email (claude007@example.com) already exists." in response.data


def test_missing_field_user_registration_error(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(email="claude007@example.com", password="FlaskIsGreat", confirm=""),
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"This field is required." in response.data


def test_user_profile_page(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude007@example.com",
            password="FlaskIsGreat",
            confirm="FlaskIsGreat",
        ),
        follow_redirects=True,
    )
    assert response.status_code == 200
    response = test_client.get("/user_profile", follow_redirects=True)
    assert response.status_code == 200
    assert b"Email Address" in response.data
    assert b"Account Actions" in response.data
    assert b"Statistics" in response.data
    assert b"First time logged in. Welcome!" in response.data


def test_user_profile_page_after_loging_in(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude@example.com",
            password="FlaskIsAwesome",
            confirm="FlaskIsAwesome",
        ),
        follow_redirects=True,
    )
    response = test_client.get("/logout", follow_redirects=True)
    response = test_client.post(
        "/login",
        data=dict(email="claude@example.com", password="FlaskIsAwesome"),
        follow_redirects=True,
    )
    response = test_client.get("/user_profile", follow_redirects=True)
    assert response.status_code == 200
    assert b"Email Address" in response.data
    assert b"Account Actions" in response.data
    assert b"Statistics" in response.data
    assert b"Last Logged In:" in response.data
    assert b"First time logged in. Welcome!" not in response.data


def test_change_email_address_page(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude@example.com",
            password="FlaskIsAwesome",
            confirm="FlaskIsAwesome",
        ),
        follow_redirects=True,
    )
    response = test_client.get("/email_change", follow_redirects=True)
    assert response.status_code == 200
    assert b"Current Email: claude@example.com" in response.data
    assert b"Please enter your new email address:" in response.data
    assert b"First time logged in. Welcome!" not in response.data


def test_change_email_address(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude@example.com",
            password="FlaskIsAwesome",
            confirm="FlaskIsAwesome",
        ),
        follow_redirects=True,
    )
    response = test_client.post(
        "/email_change",
        data=dict(email="claude1234@example.com"),
        follow_redirects=True,
    )
    response = test_client.get("/user_profile", follow_redirects=True)
    assert response.status_code == 200
    assert b"Email Address" in response.data
    assert b"claude1234@example.com" in response.data
    assert b"claude@example.com" not in response.data


def test_change_email_address_with_existing_email(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude@example.com",
            password="FlaskIsAwesome",
            confirm="FlaskIsAwesome",
        ),
        follow_redirects=True,
    )
    response = test_client.post(
        "/email_change", data=dict(email="claude@example.com"), follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Sorry, that email already exists!" in response.data
    assert b"Current Email: claude@example.com" in response.data
    assert b"Please enter your new email address:" in response.data


def test_change_password_page(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude@example.com",
            password="FlaskIsAwesome",
            confirm="FlaskIsAwesome",
        ),
        follow_redirects=True,
    )
    response = test_client.get("/password_change", follow_redirects=True)
    assert response.status_code == 200
    assert b"Password Change" in response.data


def test_change_password(test_client, init_database):
    response = test_client.post(
        "/register",
        data=dict(
            email="claude@example.com",
            password="FlaskIsAwesome",
            confirm="FlaskIsAwesome",
        ),
        follow_redirects=True,
    )
    response = test_client.post(
        "/password_change", data=dict(password="FlaskIs2Awesome"), follow_redirects=True
    )
    assert response.status_code == 200
    assert b"Password has been updated!" in response.data
    assert b"Need an account?" in response.data
    assert b"Signup!!" in response.data
    assert b"Forgot your password?" in response.data
    assert b"Reset!!" in response.data
