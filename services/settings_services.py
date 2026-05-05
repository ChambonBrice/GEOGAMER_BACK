from GEOGAMER_BACK.Library.bdd_client import get_json, post_json, patch_json


class SettingsService:
    @staticmethod
    def get_settings(user_id):
        return get_json(f"/geogamer/settings/{user_id}")

    @staticmethod
    def update_settings(user_id, data):
        normalized = SettingsService.normalize_payload(data)
        return patch_json(f"/geogamer/settings/{user_id}", normalized)

    @staticmethod
    def normalize_payload(data):
        if not data or not isinstance(data, dict):
            raise ValueError("JSON invalide")

        normalized = {}

        accepted_fields = {
            "MainVolume": ["MainVolume", "mainVolume"],
            "VolumeMusic": ["VolumeMusic", "volumeMusic"],
            "VolumeSFX": ["VolumeSFX", "volumeSFX"],
            "Vibrancy": ["Vibrancy", "vibrancy"],
            "VisualQuality": ["VisualQuality", "visualQuality"],
            "Language": ["Language", "language"],
            "Credits": ["Credits", "credits"],
        }

        for db_field, names in accepted_fields.items():
            provided = next((data[name] for name in names if name in data), None)

            if provided is None:
                continue

            if db_field in ["MainVolume", "VolumeMusic", "VolumeSFX"]:
                value = int(provided)
                if value < 0 or value > 100:
                    raise ValueError(f"{db_field} doit être compris entre 0 et 100")
                normalized[db_field] = value

            elif db_field == "Vibrancy":
                value = int(provided)
                if value not in [0, 1]:
                    raise ValueError("Vibrancy doit être 0 ou 1")
                normalized[db_field] = value

            elif db_field == "VisualQuality":
                value = int(provided)
                if value < 1 or value > 5:
                    raise ValueError("VisualQuality doit être compris entre 1 et 5")
                normalized[db_field] = value

            elif db_field == "Language":
                if not isinstance(provided, str):
                    raise ValueError("Language doit être une chaîne")

                value = provided.strip().upper()

                if len(value) != 2:
                    raise ValueError("Language doit contenir 2 caractères")

                normalized[db_field] = value

            elif db_field == "Credits":
                value = int(provided)
                if value < 0:
                    raise ValueError("Credits doit être supérieur ou égal à 0")
                normalized[db_field] = value

        if not normalized:
            raise ValueError("Aucun paramètre valide à mettre à jour")

        return normalized