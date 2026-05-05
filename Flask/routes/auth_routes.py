from flask import Blueprint, jsonify, request
from flask import Flask
from flask_cors import CORS
import re
from GEOGAMER_BACK.Flask.auth_utils import token_required
from GEOGAMER_BACK.Library.Authentification import Authentification
from GEOGAMER_BACK.Library.bdd_client import BDDAPIError
from GEOGAMER_BACK.Library.token import generate_access_token, generate_refresh_token, verify_token
from GEOGAMER_BACK.Library.bdd_client import get_json

auth_bp = Blueprint("auth", __name__)

app = Flask(__name__)
CORS(app)

def json_or_empty():
    return request.get_json(silent=True) or {}

def email_valide(email):
    pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
    return re.match(pattern, email) is not None

def password_valide(password):
    erreurs = []

    if len(password) < 10:
        erreurs.append("Le mot de passe doit contenir au moins 10 caractères")
    if not re.search(r"[A-Z]", password):
        erreurs.append("Le mot de passe doit contenir au moins une majuscule")
    if not re.search(r"\d", password):
        erreurs.append("Le mot de passe doit contenir au moins un chiffre")
    if not re.search(r"[^A-Za-z0-9]", password):
        erreurs.append("Le mot de passe doit contenir au moins un caractère spécial")

    return len(erreurs) == 0, erreurs

@auth_bp.route('/refresh', methods=['POST'])
def refresh_token_route():
    data = json_or_empty()
    refresh_token = data.get('refresh_token')
    if not refresh_token:
        return jsonify({'error': 'refresh_token manquant'}), 400
    payload = verify_token(refresh_token, expected_type='refresh')
    if not payload:
        return jsonify({'error': 'refresh_token invalide ou expiré'}), 401
    access_token = generate_access_token(payload['user_id'], payload['username'])
    return jsonify({'access_token': access_token}), 200

@auth_bp.route('/geogamer/register', methods=['POST'])
def geogamer_register():
    data = json_or_empty()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password') or data.get('pwd')
    nom = data.get('nom') or name
    age = int(data.get('age', 18))

    if not name or not email or not password:
        return jsonify({'error': 'Champs requis manquants'}), 400

    if not email_valide(email):
        return jsonify({'error': 'Email invalide'}), 400

    password_ok, password_errors = password_valide(password)
    if not password_ok:
        return jsonify({
            'error': 'Mot de passe invalide',
            'details': password_errors
        }), 400

    try:
        result = Authentification.register(
            name=name,
            email=email,
            password=password,
            nom=nom,
            age=age
        )

        return jsonify({
            'message': 'Utilisateur créé avec succès',
            'user_id': result.get('user_id'),
            'uuid': result.get('uuid')
        }), 201

    except BDDAPIError as e:
        msg = str(e).lower()
        if 'unique' in msg or 'déjà' in msg or 'already' in msg:
            return jsonify({'error': 'Username ou email déjà utilisé'}), 400
        return jsonify({'error': str(e)}), 502
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/geogamer/login', methods=['POST', 'OPTIONS'])
@auth_bp.route('/login/user', methods=['POST', 'OPTIONS'])
def geogamer_login():
    if request.method == 'OPTIONS':
        return '', 200

    data = json_or_empty()
    name = data.get('name')
    password = data.get('password') or data.get('pwd')

    if not name or not password:
        return jsonify({'error': 'name et password/pwd requis'}), 400

    try:
        remote_payload = Authentification.login(name, password)
        print("REMOTE PAYLOAD:", remote_payload)

        user = remote_payload.get('user') or remote_payload

        if not user.get('mail'):
            users = get_json('/geogamer/users')
            for u in users:
                if u.get('name') == name:
                    user['mail'] = u.get('mail') or u.get('mail')
                    break

        user_id = user.get('id') or user.get('ID') or user.get('user_id')
        username = user.get('name') or user.get('username') or name

        if not user_id:
            user_id = Authentification.get_user_id(name=username, email=user.get('mail'))

        if not user_id:
            return jsonify({'error': 'Utilisateur trouvé mais ID BDD introuvable'}), 500

        access_token = generate_access_token(user_id, username)
        refresh_token = generate_refresh_token(user_id, username)

        return jsonify({
            'message': 'Connexion réussie',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {
                'id': user_id,
                'name': username,
                'mail': user.get('mail') or data.get('mail')
            },
        }), 200

    except BDDAPIError as e:
        msg = str(e).lower()
        if any(term in msg for term in ['invalid', 'incorrect', 'unauthorized', 'identifiants invalides', '401']):
            return jsonify({'error': 'Identifiants invalides'}), 401
        return jsonify({'error': str(e)}), 502
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@auth_bp.route('/login', methods=['POST'])
def service_login():
    data = json_or_empty()

    if data.get('name') and (data.get('password') or data.get('pwd')):
        return geogamer_login()

    if not data:
        return jsonify({'error': 'Données JSON manquantes'}), 400

    user_id = data.get('user_id', 0)
    username = data.get('username') or data.get('service') or 'service'
    access_token = generate_access_token(user_id, username)
    refresh_token = generate_refresh_token(user_id, username)
    return jsonify({'access_token': access_token, 'refresh_token': refresh_token}), 200

@app.route('/logout', methods=['POST'])
@token_required
def logout():
    auth_header = request.headers.get('Authorization')
    token = auth_header.split(' ')[1]
    Authentification.logout(token)
    return jsonify({'message': 'Déconnexion réussie'}), 200