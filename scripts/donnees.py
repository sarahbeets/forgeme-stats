#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gestion des données chiffrées du tableau de bord.

  resume                    liste des mois et de leur statut
  exporter FICHIER          écrit les données en clair dans FICHIER (à garder hors du dépôt)
  importer FICHIER          remplace les données par le contenu de FICHIER (après vérification)
  ajouter-mois FICHIER      ajoute ou remplace un mois (statut « draft » par défaut)
  ajouter-campagne FICHIER  ajoute ou remplace une campagne publicitaire, analysée sur sa propre page
                            toutes phases réunies (statut « draft » par défaut)
  publier ID                rend le mois (AAAA-MM) ou la campagne visible par le client
  retirer AAAA-MM           supprime un mois en attente
  verifier [FICHIER]        contrôle la structure et repère les textes restés à rédiger
  changer-mot-de-passe      rechiffre les données avec le mot de passe de FM_NOUVEAU_MOT_DE_PASSE
                            (relancer ensuite build.py avec le nouveau mot de passe)

  initialiser FICHIER       crée data/donnees.enc à partir d'un fichier de base (auteur, historique des abonnés)

Toutes les commandes lisent le mot de passe dans FM_MOT_DE_PASSE.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from commun import cle, ecrire_donnees, lire_donnees  # noqa: E402

A_REDIGER = "À RÉDIGER"


def textes(obj, chemin=""):
    if isinstance(obj, str):
        yield chemin, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from textes(v, chemin + "." + k if chemin else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from textes(v, "%s[%d]" % (chemin, i))


def controler(donnees):
    erreurs, alertes = [], []
    ids = [m.get("id") for m in donnees.get("months", [])]
    if len(ids) != len(set(ids)):
        erreurs.append("Mois en double : %s" % ids)
    for m in donnees.get("months", []):
        if not re.fullmatch(r"\d{4}-\d{2}", str(m.get("id", ""))):
            erreurs.append("Identifiant de mois invalide : %r" % m.get("id"))
        if m.get("status") not in ("published", "draft"):
            erreurs.append("%s : statut inconnu %r" % (m.get("id"), m.get("status")))
        for res in ("facebook", "instagram"):
            if res in m and "followers" not in (m[res].get("kpi") or {}):
                alertes.append("%s : abonnés %s absents" % (m.get("id"), res))
    cids = [c.get("id") for c in donnees.get("campaigns", [])]
    if len(cids) != len(set(cids)):
        erreurs.append("Campagne en double : %s" % cids)
    for c in donnees.get("campaigns", []):
        if not re.fullmatch(r"[a-z0-9-]+", str(c.get("id", ""))):
            erreurs.append("Identifiant de campagne invalide : %r" % c.get("id"))
        if c.get("status") not in ("published", "draft"):
            erreurs.append("campagne %s : statut inconnu %r" % (c.get("id"), c.get("status")))
        if not c.get("start"):
            erreurs.append("campagne %s : date de début absente" % c.get("id"))
        for champ in ("start", "until", "end"):
            if c.get(champ) is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(c[champ])):
                erreurs.append("campagne %s : date %s invalide %r" % (c.get("id"), champ, c[champ]))
    for chemin, t in textes(donnees):
        if A_REDIGER in t:
            erreurs.append("Texte à rédiger : %s" % chemin)
        if ("—" in t or "–" in t) and not chemin.startswith("author"):
            alertes.append("Tiret long à remplacer : %s" % chemin)
    return erreurs, alertes


def afficher_controle(donnees):
    erreurs, alertes = controler(donnees)
    for a in alertes:
        print("attention :", a)
    for e in erreurs:
        print("ERREUR :", e)
    return not erreurs


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    cmd, args = argv[0], argv[1:]
    if cmd == "verifier" and args:
        donnees = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        if "months" not in donnees and "campaigns" not in donnees:
            donnees = {"campaigns": [donnees]} if "start" in donnees else {"months": [donnees]}
        ok = afficher_controle(donnees)
        print("OK" if ok else "À corriger")
        return 0 if ok else 1

    cle_ = cle()
    if cmd == "initialiser":
        from commun import FICHIER_DONNEES
        if FICHIER_DONNEES.exists():
            print("data/donnees.enc existe déjà, rien n'a été modifié.")
            return 1
        base = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        base.setdefault("months", [])
        if not afficher_controle(base):
            return 1
        ecrire_donnees(base, cle_)
        print("data/donnees.enc créé.")
        return 0
    donnees = lire_donnees(cle_)

    if cmd == "changer-mot-de-passe":
        import os
        nouveau = os.environ.get("FM_NOUVEAU_MOT_DE_PASSE", "")
        if len(nouveau) < 8:
            print("Indique le nouveau mot de passe (8 caractères minimum) dans FM_NOUVEAU_MOT_DE_PASSE.")
            return 1
        from commun import cle_pour
        ecrire_donnees(donnees, cle_pour(nouveau))
        print("Données rechiffrées avec le nouveau mot de passe. Relance build.py avec FM_MOT_DE_PASSE égal au nouveau.")
        return 0
    if cmd == "resume":
        for m in donnees["months"]:
            print("%s  %s" % (m["id"], "publié" if m.get("status") == "published" else "en attente de validation"))
        for c in donnees.get("campaigns", []):
            print("campagne %s  %s" % (c["id"], "publiée" if c.get("status") == "published" else "en attente de validation"))
        return 0
    if cmd == "exporter":
        Path(args[0]).write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Données exportées dans", args[0])
        return 0
    if cmd == "verifier":
        ok = afficher_controle(donnees)
        print("OK" if ok else "À corriger")
        return 0 if ok else 1
    if cmd == "importer":
        nouvelles = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        if not afficher_controle(nouvelles):
            return 1
        ecrire_donnees(nouvelles, cle_)
        print("Données importées.")
        return 0
    if cmd == "ajouter-mois":
        mois = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        mois.setdefault("status", "draft")
        if not afficher_controle({"months": [mois]}):
            return 1
        donnees["months"] = [m for m in donnees["months"] if m["id"] != mois["id"]] + [mois]
        ecrire_donnees(donnees, cle_)
        print("Mois %s enregistré (%s)." % (mois["id"], mois["status"]))
        return 0
    if cmd == "ajouter-campagne":
        camp = json.loads(Path(args[0]).read_text(encoding="utf-8"))
        camp.setdefault("status", "draft")
        if not afficher_controle({"campaigns": [camp]}):
            return 1
        donnees["campaigns"] = [c for c in donnees.get("campaigns", []) if c["id"] != camp["id"]] + [camp]
        ecrire_donnees(donnees, cle_)
        print("Campagne %s enregistrée (%s)." % (camp["id"], camp["status"]))
        return 0
    if cmd == "publier":
        trouve = False
        for m in donnees["months"] + donnees.get("campaigns", []):
            if m["id"] == args[0]:
                m["status"] = "published"
                trouve = True
        if not trouve:
            print("Mois ou campagne introuvable :", args[0])
            return 1
        ecrire_donnees(donnees, cle_)
        print("%s publié." % args[0])
        return 0
    if cmd == "retirer":
        avant = len(donnees["months"])
        donnees["months"] = [m for m in donnees["months"] if not (m["id"] == args[0] and m.get("status") != "published")]
        if len(donnees["months"]) == avant:
            print("Aucun mois en attente à retirer pour", args[0])
            return 1
        ecrire_donnees(donnees, cle_)
        print("Mois %s retiré." % args[0])
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
