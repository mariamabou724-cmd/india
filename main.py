import json
from pyscript import document, window
from pyscript.ffi import create_proxy

CLE = "mon_planning"
AUJOURDHUI = window.Date.new().toDateString()


def charger():
    """Lit les tâches enregistrées sur le téléphone."""
    texte = window.localStorage.getItem(CLE)
    if not texte:
        return []
    donnees = json.loads(texte)
    taches = donnees["taches"]
    if donnees["date"] != AUJOURDHUI:  # nouveau jour : on décoche tout
        for t in taches:
            t["fait"] = False
    return taches


def sauvegarder():
    window.localStorage.setItem(CLE, json.dumps({"date": AUJOURDHUI, "taches": taches}))


def cocher(tache):
    def action(event):
        tache["fait"] = not tache["fait"]
        sauvegarder()
        afficher()
    return create_proxy(action)


def supprimer(tache):
    def action(event):
        taches.remove(tache)
        sauvegarder()
        afficher()
    return create_proxy(action)


def afficher():
    """Redessine la liste, la barre et le message."""
    liste = document.querySelector("#liste")
    liste.innerHTML = ""
    for tache in sorted(taches, key=lambda t: t["heure"]):
        ligne = document.createElement("li")
        if tache["fait"]:
            ligne.className = "fait"

        case = document.createElement("input")
        case.type = "checkbox"
        case.checked = tache["fait"]
        case.onchange = cocher(tache)

        texte = document.createElement("span")
        texte.textContent = f"{tache['heure']}  {tache['nom']}"

        bouton = document.createElement("button")
        bouton.textContent = "✕"
        bouton.onclick = supprimer(tache)

        ligne.append(case, texte, bouton)
        liste.append(ligne)

    total = len(taches)
    faites = len([t for t in taches if t["fait"]])
    barre = document.querySelector("#barre")
    barre.max = total or 1
    barre.value = faites

    if total == 0:
        message = "Ajoute ta première tâche 👇"
    elif faites == total:
        message = "Journée réussie, bravo ! 🎉"
    else:
        message = f"{faites} sur {total} faites 💪"
    document.querySelector("#message").textContent = message


def ajouter(event):
    event.preventDefault()  # empêche la page de se recharger
    champ = document.querySelector("#tache")
    heure = document.querySelector("#heure")
    taches.append({"heure": heure.value, "nom": champ.value, "fait": False})
    champ.value = ""
    sauvegarder()
    afficher()


taches = charger()
document.querySelector("#formulaire").onsubmit = create_proxy(ajouter)
afficher()
