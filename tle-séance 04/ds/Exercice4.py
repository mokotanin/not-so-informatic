def somme(n):  # création de la fonction récursive
    if n < 10:  # condition d'arrêt
        return n
    return (n % 10) + somme(n // 10)  # dernier chiffre + somme des chiffres restants


print(somme(3))  # test avec 3
print(somme(36))  # test avec 36
print(somme(582))  # test avec 582
