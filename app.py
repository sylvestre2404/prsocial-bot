
import os
import requests
from flask import Flask, render_template, request

app = Flask(__name__)

API_URL = "https://api.pr.social/api/v1"


def appel_api(methode, chemin, donnees=None):
    token = os.getenv("PR_SOCIAL_API_KEY")

    if not token:
        return None, "Clé API non configurée."

    try:
        if methode == "GET":
            reponse = requests.get(
                API_URL + chemin,
                params={"api_token": token, **(donnees or {})},
                timeout=30
            )
        else:
            reponse = requests.post(
                API_URL + chemin,
                params={"api_token": token},
                json=donnees or {},
                timeout=30
            )

        reponse.raise_for_status()
        resultat = reponse.json()

        if "error" in resultat:
            return None, resultat["error"]

        return resultat, None

    except requests.RequestException as erreur:
        return None, str(erreur)
    except ValueError:
        return None, "Réponse API invalide."


def afficher_tableau(resultat_association=None, erreur_association=None):
    services_data, erreur = appel_api("GET", "/services")
    services = services_data.get("services", []) if services_data else []

    instagram = [
        s for s in services
        if s.get("platform", "").lower() == "instagram"
    ]

    potentiel = sum(
        float(s.get("reward", 0)) * int(s.get("available", 0))
        for s in services
    )

    comptes_data, erreur_comptes = appel_api(
        "GET", "/accounts",
        {"platform": "instagram", "page": 1, "limit": 50}
    )

    comptes = comptes_data.get("accounts", []) if comptes_data else []

    confirmations = []
    limites = []
    erreur_confirmation = None
    erreur_limites = None

    noms = [
        c.get("username")
        for c in comptes
        if c.get("username")
    ]

    if noms:
        confirmation_data, erreur_confirmation = appel_api(
            "GET", "/accounts/confirm",
            {"usernames": ",".join(noms)}
        )

        if confirmation_data:
            confirmations = confirmation_data.get("accounts", [])

        limites_data, erreur_limites = appel_api(
            "GET", "/accounts/limits",
            {"usernames": ",".join(noms)}
        )

        if limites_data:
            limites = limites_data.get("accounts", [])

    return render_template(
        "index.html",
        services=services,
        instagram=instagram,
        total=len(services),
        potentiel=potentiel,
        erreur=erreur,
        comptes=comptes,
        erreur_comptes=erreur_comptes,
        confirmations=confirmations,
        limites=limites,
        erreur_confirmation=erreur_confirmation,
        erreur_limites=erreur_limites,
        resultat_association=resultat_association,
        erreur_association=erreur_association
    )


@app.route("/")
def accueil():
    return afficher_tableau()


@app.route("/associer", methods=["POST"])
def associer():
    username = request.form.get("username", "").strip().lstrip("@")

    if not username:
        return afficher_tableau(
            erreur_association="Entre un nom Instagram."
        )

    resultat, erreur = appel_api(
        "POST",
        "/accounts/add",
        {
            "platform": "instagram",
            "usernames": [username]
        }
    )

    return afficher_tableau(
        resultat_association=resultat,
        erreur_association=erreur
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
