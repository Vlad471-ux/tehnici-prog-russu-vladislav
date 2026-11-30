# -*- coding: utf-8 -*-
# Laboratorul 9 (fisa: Colectii - liste, tupluri, multimi, dictionare), Lucrarea A
# Student: Russu Vladislav, SI-263
#
# enum.py - unealta de enumerare spre root (privilege escalation).
# Citeste capturile facute pe o masina Linux de laborator (SUID, sudo -l, /etc/crontab),
# aseaza constatarile in colectii si scoate un rezumat sau un raport JSON.
#
# Rulare, din radacina depozitului:
#   python -m arsenal.privesc.enum arsenal/privesc/start
#   python -m arsenal.privesc.enum arsenal/privesc/start --json
#
# ATENTIE: se ruleaza din RADACINA depozitului, cu -m. Numele "enum.py" e acelasi cu al
# modulului standard "enum" din Python. Daca rulezi din interiorul arsenal/privesc/, Python
# ar gasi intai acest fisier in locul modulului standard si s-ar strica importurile (re, json).

import argparse   # citeste argumentele din linia de comanda (folderul si --json)
import json       # scrie raportul in format JSON
import os         # os.path.join lipeste corect folderul cu numele fisierului

# Multimea binarelor cunoscute ca "scapari" (stil GTFOBins): daca un astfel de program
# are bit SUID, poate fi folosit ca sa obtii root. E MULTIME (set) pentru ca:
#   - ne intereseaza doar daca un nume EXISTA in ea, nu ordinea;
#   - verificarea "x in multime" e foarte rapida.
GTFO = {"find", "vim.basic", "vim", "nmap", "cp", "bash",
        "less", "awk", "python3", "perl"}


# ---------------------------------------------------------------------------
# A1. Citirea curata a liniilor
# ---------------------------------------------------------------------------
def citeste_linii(cale):
    """Intoarce LISTA liniilor din fisier: fara spatii la capete,
    fara linii goale si fara comentarii (care incep cu #)."""
    with open(cale, encoding="utf-8") as f:          # with inchide singur fisierul la final
        # list comprehension: pentru fiecare linie, o curat cu .strip()
        # si o pastrez doar daca nu e goala si nu incepe cu "#"
        return [ln.strip() for ln in f
                if ln.strip() and not ln.strip().startswith("#")]


# ---------------------------------------------------------------------------
# A2. Numele fisierului dintr-o cale
# ---------------------------------------------------------------------------
def nume(cale):
    """Intoarce ce e dupa ultimul "/": '/usr/bin/find' -> 'find'."""
    # rsplit("/", 1) imparte o singura data, de la DREAPTA:
    # '/usr/bin/find' -> ['/usr/bin', 'find'];  [-1] ia ultimul element
    return cale.rsplit("/", 1)[-1]


# ---------------------------------------------------------------------------
# A3. Constatarile SUID: lista de dictionare
# ---------------------------------------------------------------------------
def suid_constatari(cale):
    """Pentru fiecare cale SUID UNICA, in ordine sortata, o fisa (dict)
    cu calea, numele si riscul."""
    cai = citeste_linii(cale)
    # set(cai) arunca dublurile; sorted(...) da o lista ordonata alfabetic
    return [{"cale": c,
             "nume": nume(c),
             "risc": "mare" if nume(c) in GTFO else "normal"}
            for c in sorted(set(cai))]


# ---------------------------------------------------------------------------
# A4. sudo si cron
# ---------------------------------------------------------------------------
def sudo_constatari(cale):
    """Fiecare linie 'user : drept' devine un dict.
    Risc mare daca dreptul e NOPASSWD (ruleaza ca root fara parola)."""
    out = []
    for ln in citeste_linii(cale):
        # split(" : ", 1) taie o singura data -> 2 bucati;
        # le despachetez direct intr-un TUPLU de doua variabile
        user, drept = ln.split(" : ", 1)
        out.append({"user": user.strip(),
                    "drept": drept.strip(),
                    "risc": "mare" if "NOPASSWD" in drept else "normal"})
    return out


def cron_constatari(cale):
    """Fiecare linie din /etc/crontab: 5 campuri de program, apoi userul, apoi comanda."""
    out = []
    for ln in citeste_linii(cale):
        campuri = ln.split()                 # split() fara argument taie la spatii SI tab-uri
        user = campuri[5]                    # campurile 0..4 sunt programul, al 6-lea (index 5) e userul
        comanda = " ".join(campuri[6:])      # restul, lipit la loc cu spatii, e comanda
        # Atentie: aici NU pun cheia "risc". De aceea in main() folosesc c.get("risc"),
        # care intoarce None in loc sa crape cu KeyError.
        out.append({"user": user, "comanda": comanda})
    return out


def enumereaza(d):
    """Raportul complet: un DICTIONAR cu o cheie pe categorie,
    iar valoarea fiecarei chei e lista de constatari a categoriei."""
    return {
        "suid": suid_constatari(os.path.join(d, "suid.txt")),
        "sudo": sudo_constatari(os.path.join(d, "sudo.txt")),
        "cron": cron_constatari(os.path.join(d, "crontab.txt")),
    }


# ---------------------------------------------------------------------------
# A5. Raportul: JSON si rezumat pe categorii
# ---------------------------------------------------------------------------
def main():
    p = argparse.ArgumentParser(description="Enumerare spre root din capturi.")
    p.add_argument("capturi", help="folderul cu suid.txt, sudo.txt, crontab.txt")
    p.add_argument("--json", action="store_true", help="afiseaza raportul ca JSON")
    a = p.parse_args()

    raport = enumereaza(a.capturi)

    if a.json:
        # ensure_ascii=False pastreaza diacriticele; indent=2 il face citibil
        print(json.dumps(raport, indent=2, ensure_ascii=False))
        return

    # .items() da perechi (cheie, valoare) din dictionar: ("suid", [...]), ...
    for categorie, lista in raport.items():
        # .get("risc") si nu ["risc"]: constatarile cron nu au cheia "risc"
        mari = [c for c in lista if c.get("risc") == "mare"]
        print(f"{categorie}: {len(lista)} gasite, {len(mari)} cu risc mare")

    # Utilizatorii implicati: MULTIMEA userilor din sudo REUNITA (|) cu cei din cron.
    # Multimea pastreaza fiecare user o singura data (www-data apare in ambele).
    useri = {c["user"] for c in raport["sudo"]} | {c["user"] for c in raport["cron"]}
    print("utilizatori implicati:", ", ".join(sorted(useri)))

    # Salvez raportul LANGA enum.py (in arsenal/privesc/), nu in folderul din care rulez:
    # comanda se da din radacina depozitului, dar livrabilul cerut e arsenal/privesc/enum.json.
    # __file__ e calea acestui fisier; dirname(...) e folderul lui.
    cale_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "enum.json")
    with open(cale_json, "w", encoding="utf-8") as f:
        json.dump(raport, f, indent=2, ensure_ascii=False)
    print("Raport salvat in enum.json")


# Ruleaza main() doar cand pornesc fisierul ca program,
# nu cand il importa diferenta.py (care vrea doar nume si GTFO).
if __name__ == "__main__":
    main()
