from flask import Blueprint, jsonify, request

from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json

level_bp = Blueprint("level", __name__)

@level_bp.route('/geogamer/levels', methods=['GET'])
@token_required
def get_levels():
    try:
        query_params = request.query_string.decode("utf-8")

        path = "/geogamer/levels"
        if query_params:
            path += f"?{query_params}"

        levels = get_json(path)

        return jsonify(levels), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@level_bp.route('/geogamer/levels/<int:level_id>', methods=['GET'])
@token_required
def get_level_detail(level_id):
    try:
        level = get_json(f"/geogamer/levels/{level_id}")
        return jsonify(level), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500