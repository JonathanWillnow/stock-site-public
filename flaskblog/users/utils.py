
import os
import secrets
from PIL import Image
from flask import url_for, current_app
from flask_mail import Message
from flaskblog import mail
import pyotp


def save_picture(form_picture):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.root_path, 'static/profile_pics', picture_fn)

    output_size = (125, 125)
    i = Image.open(form_picture)
    i.thumbnail(output_size)
    i.save(picture_path)

    return picture_fn


def send_reset_email(user):
    token = user.get_reset_token()
    msg = Message('Password Reset Request',
                  sender='factorstockpicking@gmail.com',
                  recipients=[user.email])
    link = url_for('users.reset_token', token=token, _external=True).replace("http://127.0.0.1:8000", "https://besteaktien.net")
    msg.body = f'''Dear {user.username}
    
To reset your password, visit the following link:
                        
{link}

If you did not make this request then simply ignore this email and no changes will be made.

Best regards,
Your besteaktien.net team
'''
    mail.send(msg)



# def send_sub_email(user, sub_length, tier):
#     msg = Message(f'New {sub_length} Subscription user:{user.username}, id: {user.id}',
#                   sender='factorstockpicking@gmail.com',
#                   recipients=['factorstockpicking@gmail.com'])
#     msg.body = f'''Hi Team,
    
# we have a new {sub_length} month subscription for 
# user: {user.username}
# email: {user.email}
# length: {sub_length} Months
# Tier: {tier} Tier

# Please activate the trial-subscription, set the end date for the trail and create the invoice

# Best regards,
# Your factorstockpicking team
# '''
#     mail.send(msg)
