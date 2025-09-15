# project/posts/views.py

#################
#### imports ####
#################
import os
import sys
from flask import (
    render_template,
    Blueprint,
    request,
    redirect,
    url_for,
    flash,
    abort,
    jsonify,
    send_from_directory,
)
from flask_login import current_user, login_required
from flask_mail import Message
from threading import Thread
from itsdangerous import URLSafeTimedSerializer
from project import db, images, app, mail
from project.models import Post
from .forms import AddPostForm
from datetime import datetime
from random import random
from twilio.rest import TwilioRestClient
from flask_sqlalchemy import SQLAlchemy, Pagination


################
#### config ####
################

posts_blueprint = Blueprint("posts", __name__, template_folder="templates")
APP_ROOT = os.path.dirname(os.path.abspath(__file__))


##########################
#### helper functions ####
##########################


def flash_errors(form):
    for field, errors in form.errors.items():
        for error in errors:
            flash(
                u"Error in the %s field - %s"
                % (getattr(form, field).label.text, error),
                "info",
            )


def get_all_posts_with_users():
    # SQL: SELECT * FROM gyms JOIN users ON gyms.user_id = users.id;
    return db.session.query(Post, User).join(User).all()


def send_async_email(msg):
    with app.app_context():
        mail.send(msg)


def send_email(subject, recipients, text_body, html_body):
    msg = Message(subject, recipients=recipients)
    msg.body = text_body
    msg.html = html_body
    mail.send(msg)
    thr = Thread(target=send_async_email, args=[msg])
    thr.start()


def send_new_gym_text_message(user_email, writter):
    client = TwilioRestClient(app.config["ACCOUNT_SID"], app.config["AUTH_TOKEN"])
    message = client.messages.create(
        body="RwandaFitness... {} added a new post: {}".format(
            user_email, writter
        ),  # Message body, if any
        to=app.config["ADMIN_PHONE_NUMBER"],
        from_=app.config["TWILIO_PHONE_NUMBER"],
    )
    # flash('Text message sent to {}: {}'.format(app.config['ADMIN_PHONE_NUMBER'], message.body), 'success')
    return


################
#### routes ####
################


@posts_blueprint.route("/posts")
@login_required
def all_posts():
    page = request.args.get("page", 1, type=int)
    all_posts = Post.query.order_by(Post.date_created.desc()).paginate(
        page, app.config["PER_PAGE"], False
    )
    next_url = (
        url_for("posts.all_posts", page=all_posts.next_num)
        if all_posts.has_next
        else None
    )
    prev_url = (
        url_for("posts.all_posts", page=all_posts.prev_num)
        if all_posts.has_prev
        else None
    )
    return render_template(
        "all_posts.html",
        all_posts=all_posts.items,
        next_url=next_url,
        prev_url=prev_url,
    )


@posts_blueprint.route("/add_post", methods=["GET", "POST"])
def add_post():
    # Cannot pass in 'request.form' to AddRecipeForm constructor, as this will cause 'request.files' to not be
    # sent to the form.  This will cause AddRecipeForm to not see the file data.
    # Flask-WTF handles passing form data to the form, so not parameters need to be included.
    form = AddPostForm()
    if request.method == "POST":
        if form.validate_on_submit():
            new_post = Post(form.name.data, form.email.data, form.phone_number.data, form.body.data)

            db.session.add(new_post)
            db.session.commit()

            send_email(
                "OIT website Post",
                ["oit@only.co.kr"],
                "You have a new post! ",
                "<h3>You have a new post!</h3><p>{}</p><h3>From: {}</h3>, <h3>Email: {}, <h3>Phone Number: {}</h3>".format(
                    new_post.body, new_post.name, new_post.email, new_post.phone_number
                ),
            )

            flash("{} Your message was successfully sent!".format(new_post.name), "success")
            return redirect(url_for("services.contact_us"))
        else:
            flash_errors(form)
            flash("ERROR! Post was not added.", "error")
    return render_template("contact_us.html", form=form)


@posts_blueprint.route("/post/<post_id>")
@login_required
def post_details(post_id):
    # recipe_with_user = db.session.query(Recipe, User).join(User).filter(Recipe.id == recipe_id).first_or_404()
    post = Post.query.filter_by(id=post_id).first_or_404()
    if post:
        return render_template("post_details.html", post=post, post_id=post_id)
    else:

        flash("Error! That post does not exist.", "error")

    return redirect(url_for("posts.all_posts"))


@posts_blueprint.route("/delete/post/<post_id>")
@login_required
def delete_post(post_id):
    post = Post.query.filter_by(id=post_id).first_or_404()
    db.session.delete(post)
    db.session.commit()
    flash("{} was deleted.".format(post.writter), "success")
    return redirect(url_for("posts.all_posts"))
