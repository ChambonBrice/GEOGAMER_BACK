
import base64
import bcrypt

from GEOGAMER_BACK.Library.bdd_client import BDDAPIError, get_json, post_json

token_blacklist = set()

class Authentification:
    @staticmethod
    def get_user_id(name=None, email=None):
        users = get_json('/geogamer/users')
        if not isinstance(users, list):
            return None

        for user in users:
            if name and user.get('name') == name:
                return user.get('id') or user.get('ID') or user.get('user_id') or user.get('uuid')
            if email and user.get('email') == email:
                return user.get('id') or user.get('ID') or user.get('user_id') or user.get('uuid')

        return None

    @staticmethod
    def hash_password(password):
        hashed = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        )
        return hashed.decode('utf-8')

    @staticmethod
    def register(name, email, password, nom=None, age=18):
        payload = post_json('/geogamer/register', {
            'name': name,
            'nom': nom or name,
            'email': email,
            'age': age,
            'password': password,
        })

        user_id = (
            payload.get('user_id')
            or payload.get('id')
            or payload.get('ID')
            or payload.get('uuid')
            or Authentification.get_user_id(name=name, email=email)
        )

        return {
            'success': True,
            'user_id': user_id,
            'uuid': payload.get('uuid') or user_id
        }

    @staticmethod
    def login(name, password):
        return post_json('/geogamer/login', {
            'name': name,
            'password': password,
        })

    @staticmethod
    def logout(token):
        token_blacklist.add(token)
        return True

    @staticmethod
    def token_is_blacklisted(token):
        return token in token_blacklist

    @staticmethod
    def get_connection():
        raise RuntimeError('Le back ne doit plus ouvrir SQLite directement. Utilise bdd_client.')

    @staticmethod
    def get_global_leaderboard(limit):
        rows = get_json('/geogamer/leaderboard')
        rows = rows if isinstance(rows, list) else []
        out = []
        for row in rows[:limit]:
            out.append({
                'name': row.get('name'),
                'level': 1,
                'points': row.get('points', 0),
            })
        return out

    @staticmethod
    def get_local_leaderboard(country, limit=100):
        return []