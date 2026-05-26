from dotenv import load_dotenv
load_dotenv()
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from flask import Flask, jsonify
from flask_cors import CORS
from routes.auth_routes import auth_bp
from routes.settings_routes import settings_bp
from routes.profile_routes import profile_bp
from routes.leaderboard_routes import leaderboard_bp
from routes.level_routes import level_bp
from routes.subscription_routes import subscription_bp
from routes.campaign_routes import campaign_bp
from routes.game_routes import game_bp
app = Flask(__name__)
CORS(app)
app.register_blueprint(profile_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(settings_bp)
app.register_blueprint(leaderboard_bp)
app.register_blueprint(level_bp)
app.register_blueprint(subscription_bp)
app.register_blueprint(campaign_bp)
app.register_blueprint(game_bp)

@app.route('/')
def home():
    return 'API Multi Blind Test opérationnelle 🚀'

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'backend'}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)