def CREER_LABY_VIDE():
    return {}


def AJOUTER_CASE_LABY(G, S):
    if S in G.keys():
        print("Ce sommet existe déjà, impossible de le rajouter")
    else:
        G[S] = {}
    return G


lab = CREER_LABY_VIDE()
AJOUTER_CASE_LABY(lab, "11")
AJOUTER_CASE_LABY(lab, "12")
AJOUTER_CASE_LABY(lab, "13")
AJOUTER_CASE_LABY(lab, "14")
AJOUTER_CASE_LABY(lab, "15")
AJOUTER_CASE_LABY(lab, "16")
AJOUTER_CASE_LABY(lab, "17")
AJOUTER_CASE_LABY(lab, "18")
AJOUTER_CASE_LABY(lab, "21")
AJOUTER_CASE_LABY(lab, "22")
AJOUTER_CASE_LABY(lab, "23")
AJOUTER_CASE_LABY(lab, "24")
AJOUTER_CASE_LABY(lab, "25")
AJOUTER_CASE_LABY(lab, "26")
AJOUTER_CASE_LABY(lab, "27")
AJOUTER_CASE_LABY(lab, "28")
AJOUTER_CASE_LABY(lab, "31")
AJOUTER_CASE_LABY(lab, "32")
AJOUTER_CASE_LABY(lab, "33")
AJOUTER_CASE_LABY(lab, "34")
AJOUTER_CASE_LABY(lab, "35")
AJOUTER_CASE_LABY(lab, "36")
AJOUTER_CASE_LABY(lab, "37")
AJOUTER_CASE_LABY(lab, "38")
AJOUTER_CASE_LABY(lab, "41")
AJOUTER_CASE_LABY(lab, "42")
AJOUTER_CASE_LABY(lab, "43")
AJOUTER_CASE_LABY(lab, "44")
AJOUTER_CASE_LABY(lab, "45")
AJOUTER_CASE_LABY(lab, "46")
AJOUTER_CASE_LABY(lab, "47")
AJOUTER_CASE_LABY(lab, "48")

# print(lab)


def AJOUTER_PASSAGE(G, caseDeb, caseFin):
    if (
        caseDeb in G.keys()
        and caseFin in G.keys()
        and caseFin not in G.get(caseDeb).keys()
    ):
        G[caseDeb].update({caseFin: 1})
        if caseDeb != caseFin:
            G[caseFin].update({caseDeb: 1})
        return G
    else:
        print("impossible de rajouter un passage")


AJOUTER_PASSAGE(lab, "11", "21")
AJOUTER_PASSAGE(lab, "21", "22")
AJOUTER_PASSAGE(lab, "22", "23")
AJOUTER_PASSAGE(lab, "23", "13")
AJOUTER_PASSAGE(lab, "13", "14")
AJOUTER_PASSAGE(lab, "14", "15")
AJOUTER_PASSAGE(lab, "15", "25")
AJOUTER_PASSAGE(lab, "25", "26")
AJOUTER_PASSAGE(lab, "26", "16")
AJOUTER_PASSAGE(lab, "16", "17")
AJOUTER_PASSAGE(lab, "17", "18")
AJOUTER_PASSAGE(lab, "22", "32")
AJOUTER_PASSAGE(lab, "32", "42")
AJOUTER_PASSAGE(lab, "42", "43")
AJOUTER_PASSAGE(lab, "43", "44")
AJOUTER_PASSAGE(lab, "14", "24")
AJOUTER_PASSAGE(lab, "24", "34")
AJOUTER_PASSAGE(lab, "34", "35")
AJOUTER_PASSAGE(lab, "35", "36")
AJOUTER_PASSAGE(lab, "36", "46")
AJOUTER_PASSAGE(lab, "46", "45")
AJOUTER_PASSAGE(lab, "26", "36")
AJOUTER_PASSAGE(lab, "26", "27")
AJOUTER_PASSAGE(lab, "27", "37")
AJOUTER_PASSAGE(lab, "37", "36")
AJOUTER_PASSAGE(lab, "37", "47")
AJOUTER_PASSAGE(lab, "47", "48")
AJOUTER_PASSAGE(lab, "48", "38")
AJOUTER_PASSAGE(lab, "38", "28")
AJOUTER_PASSAGE(lab, "28", "18")

print(lab)
