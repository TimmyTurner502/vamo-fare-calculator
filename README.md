# VAMO Fare Calculator (Calculadora de tarifas VAMO)

Video URL: (to be added)

## What it is

A command-line tool that computes VAMO ride fares with the real
business rules of the VAMO ride-hailing project in Quetzaltenango,
Guatemala. Given a trip's distance, duration, and vehicle type, it
prints the suggested fare in whole quetzales, the driver's commission
under the active fare profile and level, and the three quick
counteroffer prices (+10%, +30%, +50%).

## How to use

Run it and answer the questions: distance in kilometers, duration in
minutes, vehicle type, fare profile (A or B), and, for profile A, the
driver's level. Bad input is rejected with a short message and asked
again, never a crash.

Example, a 5 km, 12-minute trip by car, profile A, Basic level:

```
$ python3 project.py
Calculadora de tarifas VAMO
Distancia (km): 5
Duración (min): 12
Vehículo (carro, pickup, moto, tuc-tuc): carro
Perfil (A o B): A
Nivel (Básico, Platino, Élite, Leyenda): Básico

Vehículo: carro
Tarifa sugerida: Q25
Comisión (perfil A, Basico): Q2,25
Para el piloto: Q22,75
Contraofertas:
  +10%: Q28
  +30%: Q33
  +50%: Q38
```

## Files

- `project.py`: the whole program. It holds `main`, the interactive
  flow, plus five functions at the same level: `calcular_sugerida`,
  `calcular_comision`, `aplicar_contraoferta`, `validar_vehiculo`,
  and `formatear_precio`. It uses only the Python standard library,
  so there is no `requirements.txt`.
- `test_project.py`: the pytest suite for the four calculation and
  validation functions, including the 5 km / 12-minute car trip (Q25)
  and the Q18 at 9% commission (Q1,62). Run it with
  `pytest test_project.py`.

## Business rules

The suggested fare is the maximum of the per-vehicle minimum and the
fare formula, rounded up to the next whole quetzal: Q3 base + Q2.20
per kilometer + Q0.75 per minute + Q2 service. The minimums are Q14
for car and pickup, Q8 for motorcycle, and Q7 for tuc-tuc. A 5 km,
12-minute car trip costs Q3 + Q11 + Q9 + Q2 = Q25.00, exactly Q25.
These are the fare coefficients adopted for VAMO on 27 November 2026,
replacing the earlier proposal (Q5 base, Q2.75 per kilometer).

The commission depends on the profile. Profile B (VAMO) charges a
flat 15% for every level. Profile A charges by driver level: Basic
9%, Platinum 7%, Elite 5%, and Legend 0%. The commission keeps its
cents in the driver's wallet: Q18 at 9% is Q1,62, not Q2. The quick
counteroffers add 10%, 30%, or 50% to the price, with the increase
rounded up to the next whole quetzal: Q101 +10% is Q112.

The server also applies a dynamic multiplier to the suggested fare
on dates and events (December 1.15x, Holy Week and concerts 1.3x,
with no cap: if a passenger wants to offer more, they can); this
calculator shows only the base fare.

## Design decisions

Passenger prices are always whole quetzales, rounded up, because a
driver cannot give change for cents on the street; the commission is
the exception because it lives in the wallet, where cents are exact.
Money is computed with `Decimal`, never with binary floats, so Q2.20
times 5 km is exactly Q11.00 and never Q10.999999. The fare constants
live in named variables at the top of `project.py`, so a fare change
is a one-line edit. Validation is strict but friendly: an unknown
vehicle or level raises `ValueError` inside the functions, and `main`
explains the problem and asks again. Vehicle names are accepted
case-insensitively, with or without the hyphen in "tuc-tuc". Prices are formatted
the Guatemalan way, with a comma as the decimal separator ("Q1,62"),
while whole amounts show no decimals ("Q25").
