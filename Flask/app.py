from dotenv import load_dotenv
load_dotenv()
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from flask import Flask, jsonify, request
from flask_cors import CORS
from routes.auth_routes import auth_bp
app = Flask(__name__)
CORS(app)

app.register_blueprint(auth_bp)

@app.route('/')
def home():
    return 'API Multi Blind Test opérationnelle 🚀'

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'backend'}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)