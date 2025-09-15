# project/users/views.py


#################
#### imports ####
#################

from flask import render_template, Blueprint, request, redirect, url_for, flash, abort, send_from_directory
from sqlalchemy.exc import IntegrityError
from flask_login import login_user, current_user, login_required, logout_user
from flask_mail import Message, Mail
from threading import Thread
from itsdangerous import URLSafeTimedSerializer
from datetime import datetime
from twilio.rest import TwilioRestClient
import os

from project import db, mail, app
from project.models import User, Member
from project.services.forms import AddMessageForm


################
#### config ####
################

services_blueprint = Blueprint('services', __name__)

mail = Mail()


##########################
#### helper functions ####
##########################

def flash_errors(form):
    for field, errors in form.errors.items():
        for error in errors:
            flash(u"Error in the %s field - %s" % (
                getattr(form, field).label.text,
                error
            ), 'info')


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


def send_new_services_text_message(user_email, writter):
    client = TwilioRestClient(app.config["ACCOUNT_SID"], app.config["AUTH_TOKEN"])
    message = client.messages.create(
        body="OIT... {} added a new post: {}".format(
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

@services_blueprint.route('/')
def index():     
    return render_template('index.html')


@services_blueprint.route('/about_us')
def about_us():
    return render_template('about_us.html')

@services_blueprint.route('/contact_us', methods=['GET', 'POST'])
def contact_us():
    form = AddMessageForm()

    if form.validate_on_submit():
        # Create email message
        msg = Message(
            subject="IT 365 message web",
            sender="jc.muhinyuzi@it-365.ca",
            recipients=["jc.muhinyuzi@it-365.ca"],
            html=f"""
                <h3>Un nouveau courriel!</h3>
                <p>{form.body.data}</p>
                <h3>From: {form.name.data}</h3>
                <h3>Email: {form.email.data}</h3>
            """
        )

        # Send email
        try:
            mail.send(msg)
            flash(f"{form.name.data}, votre message a été envoyé!", "success")
        except Exception as e:
            flash(f"Erreur lors de l'envoi de l'email: {e}", "error")

        return redirect(url_for("services.contact_us"))

    elif request.method == "POST":
        # Form submitted but invalid
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Erreur dans le champ {getattr(form, field).label.text}: {error}", "error")

    return render_template("contact_us.html", form=form)


@services_blueprint.route('/our_services')
def our_services():
    return render_template('our_services.html')               

@services_blueprint.route('/fiber_service')
def fiber_service():
    return render_template('fiber_service.html')

@services_blueprint.route('/cctv_service')
def cctv_service():
    return render_template('cctv_service.html') 


@services_blueprint.route('/voip_service')
def voip_service():
    return render_template('voip_service.html')  

@services_blueprint.route('/reseaux_service')
def reseaux_service():
    return render_template('reseaux_service.html') 

@services_blueprint.route('/cablage_service')
def cablage_service():
    return render_template('cablage_service.html')

@services_blueprint.route('/informatique_service')
def informatique_service():
    return render_template('informatique_service.html')  

@services_blueprint.route('/solar_service')
def solar_service():
    return render_template('solar_service.html')  

@services_blueprint.route('/radio_service')
def radio_service():
    return render_template('radio_service.html')        

@services_blueprint.route('/repairing_service')
def repairing_service():
    return render_template('repairing_service.html')  

@services_blueprint.route('/food_service')
def food_service():
    return render_template('food_service.html')   

@services_blueprint.route('/tools_service')
def tools_service():
    return render_template('tools_service.html')  

@services_blueprint.route('/machines_service')
def machines_service():
    return render_template('machines_service.html')  

@services_blueprint.route('/coffee_service')
def coffee_service():
    return render_template('coffee_service.html')            
     
@services_blueprint.route("/cameras/hitron_pdf")
def get_hitron_cameras_file():
    TOP_LEVEL_DIR = os.path.abspath(os.curdir)
    filepath = TOP_LEVEL_DIR + '/project/static/'
    return send_from_directory(filepath, 'hitron_camera.pdf')

@services_blueprint.route("/cameras/ctec_1_pdf")
def get_ctec_1_cameras_file():
    TOP_LEVEL_DIR = os.path.abspath(os.curdir)
    filepath = TOP_LEVEL_DIR + '/project/static/'
    return send_from_directory(filepath, 'Broshure_XV-8300IRD(2036HC).pdf')  

@services_blueprint.route("/cameras/ctec_2_pdf")
def get_ctec_2_cameras_file():
    TOP_LEVEL_DIR = os.path.abspath(os.curdir)
    filepath = TOP_LEVEL_DIR + '/project/static/'
    return send_from_directory(filepath, 'Broshure_XV-8400IRD(2036HS).pdf')       

@services_blueprint.route("/oit_company/profile_pdf")
def company_profile():
    TOP_LEVEL_DIR = os.path.abspath(os.curdir)
    filepath = TOP_LEVEL_DIR + '/project/static/'
    return send_from_directory(filepath, 'company_profile.pdf')    