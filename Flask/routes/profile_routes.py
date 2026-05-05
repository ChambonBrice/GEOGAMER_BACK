from flask import Blueprint, jsonify, request
import re

from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json, patch_json


profile_bp = Blueprint("profile", __name__)


def json_or_empty():
    return request.get_json(silent=True) or {}


def email_valide(email):
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.match(pattern, email) is not None


@profile_bp.route("/geogamer/profile", methods=["GET"])
@token_required
def get_profile():
    try:
        profile = get_json(f"/geogamer/profile/{request.user_id}")
        return jsonify(profile), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@profile_bp.route("/geogamer/profile", methods=["PATCH"])
@token_required
def update_profile():
    data = json_or_empty()

    allowed_fields = {"name", "nom", "email", "age"}
    payload = {}

    for field in allowed_fields:
        if field in data:
            value = data[field]

            if field == "email":
                if not isinstance(value, str) or not email_valide(value):
                    return jsonify({"error": "Email invalide"}), 400
                value = value.strip().lower()

            if field in {"name", "nom"}:
                if not isinstance(value, str) or not value.strip():
                    return jsonify({"error": f"{field} invalide"}), 400
                value = value.strip()

            if field == "age":
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    return jsonify({"error": "Age invalide"}), 400

                if value < 0 or value > 120:
                    return jsonify({"error": "Age invalide"}), 400

            payload[field] = value

    if not payload:
        return jsonify({"error": "Aucune donnée autorisée à mettre à jour"}), 400

    try:
        updated_profile = patch_json(
            f"/geogamer/profile/{request.user_id}",
            payload
        )

        return jsonify(updated_profile), 200

    except BDDAPIError as e:
        msg = str(e).lower()

        if "unique" in msg or "déjà" in msg or "already" in msg:
            return jsonify({"error": "Nom ou email déjà utilisé"}), 400

        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500