from flask import Blueprint, jsonify, request
from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json

subscription_bp = Blueprint("subscription", __name__)

@subscription_bp.route('/geogamer/subscription', methods=['GET'])
@token_required
def get_my_subscription():
    try:
        subscription = get_json(f"/geogamer/subscription/{request.user_id}")
        return jsonify(subscription), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500