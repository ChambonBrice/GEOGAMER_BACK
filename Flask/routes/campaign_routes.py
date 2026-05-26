from flask import Blueprint, jsonify, request

from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json


campaign_bp = Blueprint("campaign", __name__)

@campaign_bp.get("/geogamer/campaigns")
@token_required
def get_campaigns():
    try:
        campaigns = get_json("/geogamer/campaigns")
        return jsonify(campaigns), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@campaign_bp.get("/geogamer/campaigns/<int:campaign_id>/levels")
@token_required
def get_campaign_levels(campaign_id):
    try:
        levels = get_json(f"/geogamer/campaigns/{campaign_id}/levels/{request.user_id}")
        return jsonify(levels), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@campaign_bp.get("/geogamer/campaigns/<int:campaign_id>/progress")
@token_required
def get_campaign_progress(campaign_id):
    try:
        progress = get_json(
            f"/geogamer/campaigns/{campaign_id}/progress/{request.user_id}"
        )
        return jsonify(progress), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

    except Exception as e:
        return jsonify({"error": str(e)}), 500