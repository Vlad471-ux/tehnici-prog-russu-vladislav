# -*- coding: utf-8 -*-
# Laboratorul 9 (fisa: Colectii), Lucrarea B, pasul B4
# Student: Russu Vladislav, SI-263
#
# Test mic, cu date scrise de mana, fara retea: verifica faptul cheie al Lucrarii B,
# ca diferenta de multimi scoate EXACT ce e in "acum" si nu e in "baza".
# Rulare:  pytest -q arsenal/privesc/test_diferenta.py


def test_doar_ce_e_nou():
    acum = {"a", "b", "c"}        # ce e pe sistem azi
    baza = {"a", "b"}             # ce era pe sistemul curat
    assert acum - baza == {"c"}   # doar "c" e nou
