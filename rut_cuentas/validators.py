import re


def limpiar_rut(rut):
    rut = rut.replace(".", "").replace("-", "").upper()
    return rut


def calcular_dv(rut):
    suma = 0
    multiplo = 2

    for c in reversed(rut):
        suma += int(c) * multiplo
        multiplo += 1
        if multiplo > 7:
            multiplo = 2

    resto = suma % 11
    dv = 11 - resto

    if dv == 11:
        return "0"
    if dv == 10:
        return "K"

    return str(dv)


def validar_rut(rut):
    rut = rut.strip()

    if not re.match(r"^[0-9\.]+-[0-9kK]$", rut):
        return False

    rut_limpio = limpiar_rut(rut)
    cuerpo = rut_limpio[:-1]
    dv = rut_limpio[-1]

    if not cuerpo.isdigit():
        return False

    return calcular_dv(cuerpo) == dv