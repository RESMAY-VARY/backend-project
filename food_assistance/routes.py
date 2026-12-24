from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, request, current_app
from .extensions import db
from .models import User

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return "OK"


@main_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return {"error": "email and password required"}, 400
    if User.query.filter_by(email=email).first():
        return {"error": "email already registered"}, 409

    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return {"id": user.id, "email": user.email}, 201


@main_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    user = User.query.filter_by(email=data.get("email")).first()

    if not user or not user.check_password(data.get("password") or ""):
        return {"error": "wrong email or password"}, 401

    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    token = jwt.encode(
        {"sub": str(user.id), "role": user.role, "exp": expires},
        current_app.config["JWT_SECRET"],
        algorithm="HS256",
    )
    return {"token": token}


from flask import g
from .auth import login_required
from .models import Listing


@main_bp.route("/me")
@login_required()
def me():
    return {"user_id": g.user_id}


@main_bp.route("/listings")
def list_listings():
    return [{"id": x.id, "name": x.name, "address": x.address, "hours": x.hours} for x in Listing.query.all()]


@main_bp.route("/listings", methods=["POST"])
@login_required(role="admin")
def add_listing():
    data = request.get_json(silent=True) or {}
    fields = {k: data.get(k) for k in ("name", "address", "hours")}
    if not all(fields.values()):
        return {"error": "name, address and hours required"}, 400
    listing = Listing(**fields)
    db.session.add(listing)
    db.session.commit()
    return {"id": listing.id}, 201


@main_bp.route("/health")
def health():
    return {"status": "ok"}
