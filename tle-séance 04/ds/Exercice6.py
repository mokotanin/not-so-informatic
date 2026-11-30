def suite(n):
    if n == 0:  # condition d'arrêt
        return 0
    if n == 1:  # ""
        return 1
    if n == 2:  # ""
        return 2
    return suite(n - 1) + suite(n - 3)  # retourne Un-1 + Un-3


for n in range(5, 11):  # 5, 6, 7, 8, 9, 10
    print(f"u({n}) = {suite(n)}")
