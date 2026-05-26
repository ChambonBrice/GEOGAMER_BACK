from flask import Blueprint, jsonify, request

from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json, post_json


game_bp = Blueprint("game", __name__)


def json_or_empty():
    return request.get_json(silent=True) or {}


@game_bp.get("/geogamer/difficulties")
@token_required
def get_difficulties_with_progress():
    try:
        difficulties = get_json(f"/geogamer/difficulties/{request.user_id}")
        return jsonify(difficulties), 200
    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502
    

@game_bp.post("/geogamer/attempts")
@token_required
def create_attempt():
    try:
        data = json_or_empty()
        data["Userid"] = request.user_id

        result = post_json("/geogamer/attempts", data)
        return jsonify(result), 201
    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502

@game_bp.post("/geogamer/levels/<int:level_id>/hint")
@token_required
def use_hint(level_id):
    try:
        result = post_json(
            f"/geogamer/levels/{level_id}/hint",
            {
                "userId": request.user_id
            }
        )

        return jsonify(result), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502


@game_bp.post("/geogamer/custom-levels")
@token_required
def create_custom_level():
    try:
        data = json_or_empty()

        payload = {
            "userId": request.user_id,
            "title": data.get("title"),
            "gameName": data.get("gameName"),
            "screenshotUrl": data.get("screenshotUrl"),
            "mapLatitude": data.get("mapLatitude"),
            "mapLongitude": data.get("mapLongitude"),
            "campaignId": data.get("campaignId"),
            "difficultyId": data.get("difficultyId"),
        }

        custom_level = post_json("/geogamer/custom-levels", payload)
        return jsonify(custom_level), 201

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502


@game_bp.post("/geogamer/raffle/steam/enter")
@token_required
def enter_steam_raffle():
    try:
        result = post_json(
            "/geogamer/raffle/steam/enter",
            {
                "userId": request.user_id
            }
        )

        return jsonify(result), 200

    except BDDAPIError as e:
        return jsonify({"error": str(e)}), 502