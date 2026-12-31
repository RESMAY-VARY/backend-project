
from datetime import datetime, timedelta, timezone

import jwt

from flask import Blueprint, request, current_app, g

from .extensions import db

from .models import User, Listing

from .auth import login_required


main_bp = Blueprint("main", __name__)

def validation_error(message, field=None, code="validation_error", status_code=400):
    response = {
        "status": "error",
        "code": code,
        "message": message
    }
    if field:
        response["field"] = field
    return response, status_code



@main_bp.route("/")
def index():
    return "OK"


@main_bp.route("/auth/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")

    if not email:
        return {
            "status": "error",
            "code": "validation_error",
            "message": "Email is required.",
            "field": "email"
        }, 400

    if not password:
        return {
            "status": "error",
            "code": "validation_error",
            "message": "Password is required.",
            "field": "password"
        }, 400

    if not isinstance(password, str) or len(password) < 8:
        return {
            "status": "error",
            "code": "validation_error",
            "message": "Password must be at least 8 characters.",
            "field": "password"
        }, 400

    if User.query.filter_by(email=email).first():
        return {
            "status": "error",
            "code": "email_already_exists",
            "message": "An account with this email already exists.",
            "field": "email"
        }, 409

    user = User(email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return {
        "id": user.id,
        "email": user.email
    }, 201


@main_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    user = User.query.filter_by(email=data.get("email")).first()

    if not user or not user.check_password(data.get("password") or ""):
        return {"error": "wrong email or password"}, 401

    expires = datetime.now(timezone.utc) + timedelta(
    minutes=current_app.config["JWT_LIFETIME_MINUTES"]
)

    token = jwt.encode(
        {
            "sub": str(user.id),
            "role": user.role,
            "exp": expires
        },
        current_app.config["JWT_SECRET"],
        algorithm="HS256",
    )

    return {"token": token}


@main_bp.route("/me")
@login_required()
def me():
    user = User.query.get(g.user_id)
    return {
        "id": user.id,
        "email": user.email,
    }

@main_bp.route("/me", methods=["PATCH"])
@login_required()
def update_me():
    data = request.get_json(silent=True) or {}
    new_email = data.get("email")

    if not new_email:
        return {
            "status": "error",
            "code": "validation_error",
            "message": "Email is required.",
            "field": "email",
        }, 400

    user = User.query.get(g.user_id)
    existing = User.query.filter_by(email=new_email).first()
    if existing and existing.id != user.id:
        return {
            "status": "error",
            "code": "email_already_exists",
            "message": "An account with this email already exists.",
            "field": "email",
        }, 409

    user.email = new_email
    db.session.commit()

    return {
        "id": user.id,
        "email": user.email,
    }

@main_bp.route("/listings")
@login_required()
def list_listings():
    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    if page is None or page < 1:
        return validation_error("Page must be a positive integer.", field="page")

    if per_page is None or per_page < 1 or per_page > 100:
        return validation_error(
            "Per_page must be between 1 and 100.",
            field="per_page"
        )

    pagination = (
        Listing.query
        .filter_by(user_id=g.user_id)
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    items = [
        {
            "id": x.id,
            "name": x.name,
            "address": x.address,
            "hours": x.hours
        }
        for x in pagination.items
    ]

    return {
        "items": items,
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages
    }, 200

@main_bp.route("/listings", methods=["POST"])
@login_required()
def add_listing():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return validation_error("Request body must be a JSON object.")

    fields = {}
    for key in ("name", "address", "hours"):
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            return validation_error(
                f"{key.capitalize()} is required and must be text.",
                field=key
            )
        fields[key] = value.strip()

    listing = Listing(**fields, user_id=g.user_id)
    db.session.add(listing)
    db.session.commit()

    return {
        "id": listing.id,
        "name": listing.name,
        "address": listing.address,
        "hours": listing.hours
    }, 201

@main_bp.route("/listings/<int:listing_id>", methods=["PATCH"])
@login_required()
def update_listing(listing_id):
    listing = Listing.query.filter_by(id=listing_id, user_id=g.user_id).first()
    if listing is None:
        return {"error": "listing not found"}, 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return validation_error("Request body must be a JSON object.")

    allowed_fields = ("name", "address", "hours")
    unknown_fields = set(data) - set(allowed_fields)

    if unknown_fields:
        field = sorted(unknown_fields)[0]
        return validation_error(f"Unknown field: {field}.", field=field)

    if not data:
        return validation_error("Provide at least one field to update.")

    for key, value in data.items():
        if not isinstance(value, str) or not value.strip():
            return validation_error(
                f"{key.capitalize()} must be non-empty text.",
                field=key
            )

    for key, value in data.items():
        setattr(listing, key, value.strip())

    db.session.commit()

    return {
        "id": listing.id,
        "name": listing.name,
        "address": listing.address,
        "hours": listing.hours
    }, 200

@main_bp.route("/listings/<int:listing_id>", methods=["DELETE"])
@login_required()
def delete_listing(listing_id):
    listing = Listing.query.filter_by(id=listing_id, user_id=g.user_id).first()

    if listing is None:
        return {"error": "listing not found"}, 404

    db.session.delete(listing)
    db.session.commit()

    return {"message": "listing deleted", "id": listing_id}, 200


@main_bp.route("/listings/<int:listing_id>")
@login_required()
def get_listing(listing_id):
    listing = Listing.query.filter_by(id=listing_id, user_id=g.user_id).first()

    if listing is None:
        return {"error": "listing not found"}, 404

    return {
        "id": listing.id,
        "name": listing.name,
        "address": listing.address,
        "hours": listing.hours
    }


@main_bp.route("/health")
def health():
    return {"status": "ok"}

