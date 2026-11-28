"""Calculadora de tarifas VAMO — proyecto final de CS50 Python.

Programa de línea de comandos que calcula la tarifa sugerida de un
viaje de VAMO con las reglas reales del proyecto (decididas por
Freddy), la comisión según el perfil y el nivel del piloto, y las
tres contraofertas rápidas (+10 % / +30 % / +50 %).

Reglas de negocio (verificadas contra el código del servidor VAMO):

- Sugerida = máx(mínimo por vehículo,
  techo(Q3 base + Q2.20/km + Q0.75/min + Q2 servicio)).
  Son los coeficientes adoptados por Freddy el 2026-11-27, en
  lugar de la propuesta anterior (Q5 base + Q2.75/km). Con
  5 km / 12 min en carro dan Q25.00, es decir Q25 exactos.
  El mínimo por vehículo es el mínimo absoluto del servidor
  (carro/pickup Q14, moto Q8, tuc-tuc Q7). La fórmula Q2/km +
  Q0.75/min SIN base ni servicio es el PISO del servidor
  (precio_minimo), no la sugerida: con 5 km / 12 min daría Q19,
  no Q25. Este programa calcula la SUGERIDA.
- Comisión: perfil B (VAMO) 15 % fija para todos los niveles;
  perfil A: Básico 9 %, Platino 7 %, Élite 5 %, Leyenda 0 %.
  La comisión conserva sus centavos (Q18 al 9 % = Q1,62).
- Contraoferta: precio + porcentaje, redondeado ARRIBA al
  quetzal entero (como en el servidor: aplicar_porcentaje).
- Solo librería estándar: no hace falta requirements.txt.
"""

import math
import re
import sys
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

BASE_Q = Decimal("3")
POR_KM_Q = Decimal("2.20")
POR_MIN_Q = Decimal("0.75")
SERVICIO_Q = Decimal("2")

MINIMO_POR_VEHICULO = {
    "carro": 14,
    "pickup": 14,
    "moto": 8,
    "tuctuc": 7,
}

MOSTRAR_VEHICULO = {
    "carro": "carro",
    "pickup": "pickup",
    "moto": "moto",
    "tuctuc": "tuc-tuc",
}

TASAS_PERFIL_A = {
    "BASICO": Decimal("9"),
    "PLATINO": Decimal("7"),
    "ELITE": Decimal("5"),
    "LEYENDA": Decimal("0"),
}
TASA_PERFIL_B = Decimal("15")

_NUMERO_RE = re.compile(r"^\d+(\.\d+)?$")


def validar_vehiculo(tipo):
    """Devuelve la clave canónica del vehículo o lanza ValueError.

    Acepta "carro", "pickup", "moto", "tuc-tuc" y el alias "tuctuc",
    sin importar mayúsculas ni espacios al inicio o al final.
    Un tipo desconocido lanza ValueError (nunca un KeyError).
    """
    clave = (tipo or "").strip().lower()
    if re.fullmatch(r"tuc[-\s]?tuc", clave):
        clave = "tuctuc"
    if clave not in MINIMO_POR_VEHICULO:
        raise ValueError(f"Tipo de vehículo desconocido: {tipo!r}")
    return clave


def calcular_sugerida(km, minutos, vehiculo):
    """Tarifa sugerida en quetzales enteros.

    máx(mínimo por vehículo,
        techo(Q3 base + Q2.20/km + Q0.75/min + Q2 servicio)).
    La distancia y la duración no pueden ser negativas; el vehículo
    debe ser uno conocido (ver validar_vehiculo).
    """
    clave = validar_vehiculo(vehiculo)
    km_d = Decimal(str(km))
    min_d = Decimal(str(minutos))
    if km_d < 0 or min_d < 0:
        raise ValueError("La distancia y la duración no pueden ser negativas.")
    total = BASE_Q + POR_KM_Q * km_d + POR_MIN_Q * min_d + SERVICIO_Q
    entero = math.ceil(total)
    return max(MINIMO_POR_VEHICULO[clave], entero)


def calcular_comision(precio, perfil, nivel):
    """Comisión en quetzales con centavos (Decimal).

    Perfil B: 15 % fija para todos los niveles. Perfil A: Básico 9 %,
    Platino 7 %, Élite 5 %, Leyenda 0 %. La comisión conserva sus
    centavos (redondeo HALF_UP a dos decimales, como en el servidor).
    Perfil o nivel desconocido lanza ValueError.
    """
    if Decimal(str(precio)) < 0:
        raise ValueError("El precio no puede ser negativo.")
    perfil_norm = (perfil or "").strip().upper()
    if perfil_norm == "B":
        tasa = TASA_PERFIL_B
    elif perfil_norm == "A":
        nivel_norm = (
            (nivel or "")
            .strip()
            .upper()
            .replace("Á", "A")
            .replace("É", "E")
        )
        try:
            tasa = TASAS_PERFIL_A[nivel_norm]
        except KeyError:
            raise ValueError(f"Nivel desconocido: {nivel!r}") from None
    else:
        raise ValueError(f"Perfil desconocido: {perfil!r} (usa A o B)")
    bruto = Decimal(str(precio)) * tasa / Decimal("100")
    return bruto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def aplicar_contraoferta(precio, porcentaje):
    """Precio tras una contraoferta, en quetzales enteros.

    El aumento es el porcentaje del precio, redondeado ARRIBA al
    quetzal entero: Q101 +10 % → Q112. El precio debe ser entero
    y el porcentaje un entero mayor que cero.
    """
    precio_d = Decimal(str(precio))
    if precio_d < 0 or precio_d % 1 != 0:
        raise ValueError("El precio debe ser en quetzales enteros.")
    if not isinstance(porcentaje, int) or isinstance(porcentaje, bool):
        raise ValueError("El porcentaje debe ser un número entero.")
    if porcentaje <= 0:
        raise ValueError("El porcentaje debe ser mayor que cero.")
    aumento = (precio_d * Decimal(porcentaje) / Decimal(100)).quantize(
        Decimal("1"), rounding=ROUND_CEILING
    )
    return int(precio_d + aumento)


def formatear_precio(cantidad):
    """Quetzales como texto: "Q25" para enteros, "Q1,62" con centavos.

    Usa la coma decimal, como en Guatemala. La comisión conserva sus
    centavos; el precio del viaje va en quetzales enteros.
    """
    valor = Decimal(str(cantidad)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    if valor == valor.to_integral_value():
        return f"Q{int(valor)}"
    enteros, _, centavos = format(valor, "f").partition(".")
    return f"Q{enteros},{centavos}"


def _pedir_numero(mensaje, positivo):
    """Pide un número por teclado; vuelve a pedirlo si es inválido."""
    while True:
        texto = input(mensaje).strip()
        if not _NUMERO_RE.fullmatch(texto):
            print("Eso no es un número válido. Inténtalo de nuevo.")
            continue
        valor = float(texto)
        if positivo and valor <= 0:
            print("Debe ser mayor que cero. Inténtalo de nuevo.")
            continue
        return valor


def _pedir_vehiculo():
    """Pide el tipo de vehículo; vuelve a pedirlo si es desconocido."""
    while True:
        try:
            return validar_vehiculo(
                input("Vehículo (carro, pickup, moto, tuc-tuc): ")
            )
        except ValueError:
            print("Vehículo desconocido. Usa carro, pickup, moto o tuc-tuc.")


def _pedir_perfil():
    """Pide el perfil de tarifa: A (inDrive) o B (VAMO)."""
    while True:
        perfil = input("Perfil (A o B): ").strip().upper()
        if perfil in ("A", "B"):
            return perfil
        print("Perfil inválido. Escribe A o B.")


def _pedir_nivel():
    """Pide el nivel del piloto (solo para el perfil A)."""
    while True:
        nivel = (
            input("Nivel (Básico, Platino, Élite, Leyenda): ")
            .strip()
            .upper()
            .replace("Á", "A")
            .replace("É", "E")
        )
        if nivel in TASAS_PERFIL_A:
            return nivel
        print("Nivel inválido. Usa Básico, Platino, Élite o Leyenda.")


def main():
    """Calculadora interactiva de tarifas VAMO."""
    print("Calculadora de tarifas VAMO")
    print("Sugerida, comisión y contraofertas con las reglas de VAMO.")
    try:
        km = _pedir_numero("Distancia (km): ", positivo=True)
        minutos = _pedir_numero("Duración (min): ", positivo=False)
        vehiculo = _pedir_vehiculo()
        perfil = _pedir_perfil()
        nivel = _pedir_nivel() if perfil == "A" else None
    except EOFError:
        print("\nSaliendo.")
        sys.exit(0)

    sugerida = calcular_sugerida(km, minutos, vehiculo)
    comision = calcular_comision(sugerida, perfil, nivel)
    print()
    print(f"Vehículo: {MOSTRAR_VEHICULO[vehiculo]}")
    print(f"Tarifa sugerida: {formatear_precio(sugerida)}")
    if perfil == "B":
        print(f"Comisión (perfil B, 15 % fija): {formatear_precio(comision)}")
    else:
        print(f"Comisión (perfil A, {nivel.title()}): {formatear_precio(comision)}")
    print(f"Para el piloto: {formatear_precio(sugerida - comision)}")
    print("Contraofertas:")
    for porcentaje in (10, 30, 50):
        precio = aplicar_contraoferta(sugerida, porcentaje)
        print(f"  +{porcentaje}%: {formatear_precio(precio)}")


if __name__ == "__main__":
    main()
