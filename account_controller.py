from flask import Blueprint, render_template, request, redirect, url_for, session
from models.user import User
from models.verification_code import VerificationCode
from services.access_guard import AccessGuard
from services.mailer import Mailer

account_bp = Blueprint("account", __name__, url_prefix="/account")


def show_account(user, error=None, message=None, code_sent=False, status=200):
    return render_template("account/profile.html", user=user, error=error,
                           message=message, code_sent=code_sent), status


def load_current_user():
    """The logged-in user, or None if the account no longer exists."""
    return User.find_by_id(session["user_id"])


@account_bp.route("/")                                      # profile page
@AccessGuard.require_login
def view_profile():
    user = load_current_user()
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))
    return show_account(user)


@account_bp.route("/name", methods=["POST"])                # account management
@AccessGuard.require_login
def update_name():
    user = load_current_user()
    name = request.form.get("name", "")
    error = User.validate_name(name)
    if error:
        return show_account(user, error=error, status=400)
    User.update_name(user.id, name)
    session["name"] = name.strip()
    user.name = name.strip()
    return show_account(user, message="Your name was updated")


@account_bp.route("/password/code", methods=["POST"])       # FR-4 step 1: email a code
@AccessGuard.require_login
def request_code():
    user = load_current_user()
    code = VerificationCode.issue(user.id)
    try:
        Mailer.send_verification_code(user.email, code)
    except Exception:
        return show_account(user, error="Could not send the email. Try again later",
                            status=500)
    return show_account(user, message="A 6-digit code was sent to " + user.email,
                        code_sent=True)


@account_bp.route("/password", methods=["POST"])            # FR-4 step 2: code + new password
@AccessGuard.require_login
def change_password():
    user = load_current_user()
    error = User.validate_new_password(request.form.get("new_password", ""),
                                       request.form.get("confirm_password", ""))
    if error is None:
        error = VerificationCode.verify(user.id, request.form.get("code", ""))
    if error:
        return show_account(user, error=error, code_sent=True, status=400)

    User.update_password(user.id, request.form.get("new_password", ""))
    return show_account(user, message="Your password was changed")
