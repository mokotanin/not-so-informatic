def tri_rapide(T):
    if len(T) <= 1:
        return T
    else:
        pivot = T[len(T) // 2]  # valeur de pivot
        Tinf = [x for x in T if x < pivot]  # éléments < pivot
        Tpivot = [x for x in T if x == pivot]  # éléments = pivot
        Tsup = [x for x in T if x > pivot]  # éléments > pivot
        return tri_rapide(Tinf) + Tpivot + tri_rapide(Tsup)


t = [-4, 1, 9, 5, 8, 2, 0, 6, 7]
print(tri_rapide(t))
