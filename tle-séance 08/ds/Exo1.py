def CREER_GRAPHE_VIDE():
    return {}


def AJOUTER_SOMMET(G, S):
    if S in G.keys():
        print("Ce sommet existe déjà, impossible de le rajouter")
    else:
        G[S] = list()

    return G


def AJOUTER_ARC(G, sd, sf):
    if sd in G.keys() and sf in G.keys() and G.get(sd) != sf:
        G[sd].append(sf)
        return G
    else:
        print("Impossible de rajouter cet arc")


def nbSommet(G):
    return len(G)


gr = CREER_GRAPHE_VIDE()
AJOUTER_SOMMET(gr, 0)
AJOUTER_SOMMET(gr, 1)
AJOUTER_SOMMET(gr, 2)
AJOUTER_SOMMET(gr, 3)

AJOUTER_ARC(gr, 0, 1)
AJOUTER_ARC(gr, 1, 0)
AJOUTER_ARC(gr, 1, 2)
AJOUTER_ARC(gr, 1, 3)
AJOUTER_ARC(gr, 0, 2)
AJOUTER_ARC(gr, 0, 3)

print(gr)
