import os, sys, glob

import pytest
from project import app, db
import io
from io import BytesIO
from flask_sqlalchemy import SQLAlchemy
from flask_uploads import UploadSet, IMAGES, configure_uploads
from project.models import (
    User,
    Article,
    Gym,
    Trainer,
    ArticleVideo,
    GymVideo,
    TrainerVideo,
    ArticlePhoto,
    GymPhoto,
    TrainerPhoto,
)
from sqlalchemy.exc import IntegrityError


APP_ROOT = os.path.dirname(os.path.abspath(__file__))
TOP_LEVEL_DIR = os.path.abspath(os.curdir)


@pytest.fixture(scope="module")
def new_user():
    user = User("claude@example.com", "FlaskIsAwesome", role="admin")
    return user


@pytest.fixture(scope="module")
def test_client():
    flask_app = app
    flask_app.config["DEBUG"] = False
    flask_app.config["SECRET_KEY"] = "bad_secret_key"
    flask_app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
        APP_ROOT, "app_test.db"
    )
    flask_app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    flask_app.config["BCRYPT_LOG_ROUNDS"] = 4
    flask_app.config["TESTING"] = True
    flask_app.config["WTF_CSRF_ENABLED"] = False
    flask_app.config["UPLOADS_DEFAULT_DEST"] = (
        TOP_LEVEL_DIR + "/project/static/test_images/"
    )
    flask_app.config["UPLOADS_DEFAULT_URL"] = "/static/test_images/"
    flask_app.config["UPLOADED_IMAGES_DEST"] = (
        TOP_LEVEL_DIR + "/project/static/test_images/"
    )
    flask_app.config["UPLOADED_IMAGES_URL"] = "/static/test_images/"

    # Configure the image uploading via Flask-Uploads
    images = UploadSet("images", IMAGES)
    configure_uploads(app, images)

    # Flask provides a way to test your application by exposing the Werkzeug test Client
    # and handling the context locals for you.
    testing_client = flask_app.test_client()

    # Establish an application context before running the tests.
    ctx = flask_app.app_context()
    ctx.push()

    yield testing_client  # this is where the testing happens!
    ctx.pop()
    fileList = glob.glob(TOP_LEVEL_DIR + "/project/static/test_images/*.jpg")
    for filePath in fileList:
        os.remove(filePath)


@pytest.fixture(scope="module")
def init_database():
    # Create the database and the database table
    db.create_all()

    # Insert user data
    user1 = User(
        email="claude@example.com", plaintext_password="FlaskIsAwesome", role="admin"
    )
    user2 = User(email="norbert@example.com", plaintext_password="PaSsWoRd")

    db.session.add(user1)
    db.session.add(user2)

    # Commit the changes for the users

    # Insert trainer data
    trainer1 = Trainer(
        trainer_name="Eric",
        trainer_url_name="eric_cali",
        trainer_sex="Test",
        trainer_email="Test",
        trainer_phone_number="Test",
        trainer_type="Test",
        trainer_introduction="Test",
        trainer_english="Test",
        trainer_city="Kigali",
        trainer_address="Kicukiro",
        trainer_facebook="Test",
        trainer_instagram="Test",
        trainer_twitter="Test",
        image_filename="image003.jpg",
        image_url=TOP_LEVEL_DIR + "/project/static/test_images/image003.jpg",
    )
    db.session.add(trainer1)

    # Commit the changes for the trainer

    # Insert gym data
    gym1 = Gym(
        gym_name="Body Fuel",
        gym_url_name="body_fuel",
        gym_description="Test",
        gym_english="Test",
        gym_city="Kigali",
        gym_address="Remera",
        gym_facebook="Test",
        gym_instagram="Test",
        gym_twitter="Test",
        image_filename="image001.jpg",
        image_url=TOP_LEVEL_DIR + "/project/static/test_images/image001.jpg",
    )
    db.session.add(gym1)

    # Commit the changes for the gym

    # Insert article data
    article1 = Article(
        article_title="Article test",
        en_title="Article test english",
        article_category="Category",
        en_category="Category english",
        article_summary="Summary",
        en_summary="Summary english",
        article_content="Content",
        en_content="Content english",
        article_video_img="",
        article_video_id="",
        image_filename="image006.jpg",
        image_url=TOP_LEVEL_DIR + "/project/static/test_images/image006.jpg",
    )
    db.session.add(article1)

    # Commit the changes for the article

    # Insert gymvideo data
    gymvideo1 = GymVideo(
        video_title="video for Body Fuel",
        video_type="gym",
        video_comment="Body Fuel test video",
        video_youtube_id="rqNjhkn9zjo",
        gym_id=1,
    )
    db.session.add(gymvideo1)

    # Insert trainervideo data

    trainervideo1 = TrainerVideo(
        video_title="video for Eric",
        video_type="trainer",
        video_comment="Eric test video",
        video_youtube_id="rqNjhkn9zjo",
        trainer_id=1,
    )
    db.session.add(trainervideo1)

    # Insert articlevideo data

    articlevideo1 = ArticleVideo(
        video_title="video for article test",
        video_type="article",
        video_comment="article test video",
        video_youtube_id="rqNjhkn9zjo",
        article_id=1,
    )
    db.session.add(articlevideo1)

    # Insert trainerphoto data

    trainerphoto1 = TrainerPhoto(
        image_title="image for Eric test",
        image_type="trainer",
        image_comment="trainer test image",
        trainer_id=1,
        image_filename="image003.jpg",
        image_url=TOP_LEVEL_DIR + "/project/static/test_images/image003.jpg",
    )
    db.session.add(trainerphoto1)

    # Insert gymphoto data

    gymphoto1 = GymPhoto(
        image_title="image for Body Fuel test",
        image_type="gym",
        image_comment="gym test image",
        gym_id=1,
        image_filename="image001.jpg",
        image_url=TOP_LEVEL_DIR + "/project/static/test_images/image001.jpg",
    )
    db.session.add(gymphoto1)

    # Insert articlephoto data

    articlephoto1 = ArticlePhoto(
        image_title="Article test",
        en_title="Article test english",        
        image_type="article",
        image_comment="article test image",
        article_id=1,
        image_filename="image003.jpg",
        image_url=TOP_LEVEL_DIR + "/project/static/test_images/image003.jpg",
    )
    db.session.add(articlephoto1)

    # Commit all the changes

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()

    yield db  # this is where the testing happens!

    db.drop_all()


@pytest.fixture(scope="module")
def login_admin(test_client, init_database):
    return test_client.post(
        "/login",
        data=dict(email="claude@example.com", password="FlaskIsAwesome"),
        follow_redirects=True,
    )
