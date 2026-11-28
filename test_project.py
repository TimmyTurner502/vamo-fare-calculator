from decimal import Decimal

import pytest

from project import (
    aplicar_contraoferta,
    calcular_comision,
    calcular_sugerida,
    formatear_precio,
    validar_vehiculo,
)


def test_calcular_sugerida():
    # Ejemplo de Freddy: 5 km / 12 min en carro -> Q25.
    assert calcular_sugerida(5, 12, "carro") == 25
    assert calcular_sugerida(5, 12, "pickup") == 25
    # Viaje corto: manda el mínimo por vehículo.
    assert calcular_sugerida(0, 0, "carro") == 14
    assert calcular_sugerida(0.5, 1, "carro") == 14
    assert calcular_sugerida(0, 0, "moto") == 8
    assert calcular_sugerida(0, 0, "tuc-tuc") == 7
    assert calcular_sugerida(0, 0, "tuctuc") == 7
    # El redondeo siempre es hacia arriba, nunca hacia abajo.
    assert calcular_sugerida(3, 7, "carro") == 17  # Q16.85 -> Q17
    assert calcular_sugerida(10, 20, "carro") == 42  # Q42.00 exactos
    # Tipo desconocido -> ValueError.
    with pytest.raises(ValueError):
        calcular_sugerida(5, 12, "bicicleta")
    # Negativos -> ValueError.
    with pytest.raises(ValueError):
        calcular_sugerida(-1, 10, "carro")
    with pytest.raises(ValueError):
        calcular_sugerida(5, -10, "carro")


def test_calcular_comision():
    # Q18 al 9 % -> Q1,62 (la comisión conserva sus centavos).
    assert calcular_comision(18, "A", "BASICO") == Decimal("1.62")
    assert calcular_comision(18, "A", "Básico") == Decimal("1.62")
    # Demo 1: Q25 al 9 % -> Q2,25; en perfil B, 15 % -> Q3,75.
    assert calcular_comision(25, "A", "BASICO") == Decimal("2.25")
    assert calcular_comision(25, "B", "BASICO") == Decimal("3.75")
    assert calcular_comision(30, "A", "PLATINO") == Decimal("2.10")
    assert calcular_comision(30, "A", "ELITE") == Decimal("1.50")
    # Perfil B: 15 % fija en cualquier nivel.
    assert calcular_comision(100, "B", "BASICO") == Decimal("15.00")
    assert calcular_comision(100, "B", "LEYENDA") == Decimal("15.00")
    # Nivel Leyenda en perfil A: 0 %.
    assert calcular_comision(100, "A", "LEYENDA") == Decimal("0.00")
    # Perfil o nivel desconocido -> ValueError.
    with pytest.raises(ValueError):
        calcular_comision(100, "C", "BASICO")
    with pytest.raises(ValueError):
        calcular_comision(100, "A", "ORO")


def test_aplicar_contraoferta():
    assert aplicar_contraoferta(100, 10) == 110
    assert aplicar_contraoferta(100, 30) == 130
    assert aplicar_contraoferta(100, 50) == 150
    # Demo 1: Q25 +10 % -> Q28; +30 % -> Q33; +50 % -> Q38.
    assert aplicar_contraoferta(25, 10) == 28
    assert aplicar_contraoferta(25, 30) == 33
    assert aplicar_contraoferta(25, 50) == 38
    # El aumento se redondea ARRIBA: Q101 +10 % -> Q112.
    assert aplicar_contraoferta(101, 10) == 112
    with pytest.raises(ValueError):
        aplicar_contraoferta(100, 0)
    with pytest.raises(ValueError):
        aplicar_contraoferta(100, -10)


def test_validar_vehiculo():
    assert validar_vehiculo("carro") == "carro"
    assert validar_vehiculo("PICKUP") == "pickup"
    assert validar_vehiculo("  Moto ") == "moto"
    assert validar_vehiculo("tuc-tuc") == "tuctuc"
    assert validar_vehiculo("TUCTUC") == "tuctuc"
    with pytest.raises(ValueError):
        validar_vehiculo("bicicleta")
    with pytest.raises(ValueError):
        validar_vehiculo("")


def test_formatear_precio():
    assert formatear_precio(25) == "Q25"
    assert formatear_precio(30) == "Q30"
    assert formatear_precio(14) == "Q14"
    assert formatear_precio(Decimal("1.62")) == "Q1,62"
    assert formatear_precio(Decimal("0.00")) == "Q0"
    assert formatear_precio(Decimal("2.50")) == "Q2,50"
