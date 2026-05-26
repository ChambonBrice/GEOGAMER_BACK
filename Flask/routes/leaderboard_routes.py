from flask import Blueprint, jsonify, request
from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json

leaderboard_bp = Blueprint("leaderboard", __name__)

def json_or_empty():
    return request.get_json(silent=True) or {}

@leaderboard_bp.route('/geogamer/leaderboard', methods=['GET'])
@token_required
def get_leaderboard():
    try:
        limit = request.args.get("limit", default=50, type=int)

        if limit < 1:
            limit = 50

        if limit > 100:
            limit = 100

        leaderboard = get_json(f"/geogamer/leaderboard?limit={limit}")

        return jsonify(leaderboard), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500 
