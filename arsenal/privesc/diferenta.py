# -*- coding: utf-8 -*-
# Laboratorul 9 (fisa: Colectii), Lucrarea B
# Student: Russu Vladislav, SI-263
#
# diferenta.py - compara masina de azi cu o imagine curata a sistemului.
# Cu diferenta de multimi scoate exact fisierele SUID aparute, apoi le filtreaza
# pe cele periculoase.
#
# Rulare, din radacina depozitului:
#   python -m arsenal.privesc.diferenta

import os

# Refolosesc din enum.py: citirea curata, numele dintr-o cale si multimea GTFO.
# Datorita lui  if __name__ == "__main__"  din enum.py, importul NU ruleaza main() de acolo.
from arsenal.privesc.enum import citeste_linii, nume, GTFO

# Folderul start/ e langa acest fisier; asa scriptul merge oricare ar fi folderul din care il rulez.
START = os.path.join(os.path.dirname(os.path.abspath(__file__)), "start")


# ---------------------------------------------------------------------------
# B1. Doua multimi: curat si acum
# ---------------------------------------------------------------------------
def cai(fisier):
    """Intoarce MULTIMEA cailor din fisier. Multime, pentru ca:
    - o cale conteaza o singura data (dublura /usr/bin/passwd dispare);
    - pe multimi pot face diferenta cu un singur operator."""
    return set(citeste_linii(fisier))


def main():
    baza = cai(os.path.join(START, "baza_suid.txt"))   # sistemul curat, de referinta
    acum = cai(os.path.join(START, "suid.txt"))        # sistemul de azi
    print("baza:", len(baza), " acum:", len(acum))

    # -----------------------------------------------------------------------
    # B2. Diferenta: ce a aparut
    # -----------------------------------------------------------------------
    # acum - baza = elementele care sunt in "acum" si NU sunt in "baza".
    # Un singur operator, fara bucla dubla.
    noi = acum - baza
    print(len(noi), "SUID noi fata de sistemul curat")
    for c in sorted(noi):            # sorted, pentru ca o multime nu are ordine
        print(" ", c)

    # -----------------------------------------------------------------------
    # B3. Dictionar de risc si filtrul final
    # -----------------------------------------------------------------------
    # dict comprehension: fisa  nume -> risc  pentru fiecare SUID nou
    risc = {nume(c): ("mare" if nume(c) in GTFO else "normal") for c in noi}
    print("risc pe nume:", dict(sorted(risc.items())))

    # list comprehension cu if: pastrez doar caile noi al caror nume e in GTFO
    periculoase = [c for c in sorted(noi) if nume(c) in GTFO]
    print("periculoase NOI:", periculoase)


if __name__ == "__main__":
    main()
