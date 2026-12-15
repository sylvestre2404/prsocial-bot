import os
import requests
from datetime import datetime, timezone

API_URL = "https://api.pr.social/api/v1"
API_KEY = os.getenv("PR_SOCIAL_API_KEY")


def appeler_api(endpoint, params=None):
    if not API_KEY:
        print("ERREUR : clé API absente.")
        return None

    try:
        response = requests.get(
            API_URL + endpoint,
            params={
                "api_token": API_KEY,
                **(params or {})
            },
            timeout=30
        )

        response.raise_for_status()
        data = response.json()

        if "error" in data:
            print("Erreur API :", data["error"])
            return None

        return data

    except requests.RequestException as erreur:
        print("Erreur de connexion :", erreur)
        return None


def main():
    print("================================")
    print("       PR SOCIAL BOT")
    print("================================")
    print("Démarrage :", datetime.now(timezone.utc).isoformat())

    services_data = appeler_api("/services")

    if services_data:
        services = services_data.get("services", [])
        print("Services disponibles :", len(services))

        for service in services:
            print(
                service.get("name"),
                "| Récompense :",
                service.get("reward"),
                "| Disponibles :",
                service.get("available")
            )

    comptes_data = appeler_api(
        "/accounts",
        {
            "platform": "instagram",
            "page": 1,
            "limit": 50
        }
    )

    if comptes_data:
        comptes = comptes_data.get("accounts", [])
        print("Comptes Instagram :", len(comptes))

        for compte in comptes:
            print(
                "@",
                compte.get("username"),
                "| Statut :",
                compte.get("status"),
                "| Vérification :",
                compte.get("check_status")
            )

    print("Exécution terminée.")


if __name__ == "__main__":
    main()
