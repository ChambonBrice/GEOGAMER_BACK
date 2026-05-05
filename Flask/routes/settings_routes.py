from flask import Blueprint, request, jsonify
from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError
from GEOGAMER_BACK.services.settings_services import SettingsService

settings_bp = Blueprint("settings", __name__)

@settings_bp.get("/geogamer/settings")
@token_required
def get_my_settings():
    try:
        settings = SettingsService.get_settings(request.user_id)
        return jsonify(settings), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@settings_bp.patch("/geogamer/settings")
@token_required
def update_my_settings():
    try:
        data = request.get_json(silent=True) or {}
        settings = SettingsService.update_settings(request.user_id, data)
        return jsonify(settings), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500