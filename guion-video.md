# Guion del video — Proyecto final CS50 Python
# Calculadora de tarifas VAMO
# Duración objetivo: ~2:30 (máximo 3:00). Grabar en español, mostrando la terminal.

## 0:00 – 0:20 | Presentación
«Hola, soy Freddy Gómez. Mi proyecto final de CS50 Python es una
calculadora de tarifas para VAMO, mi proyecto de viajes en
Quetzaltenango. Con la distancia, el tiempo y el vehículo, calcula
la tarifa sugerida, la comisión del piloto y las contraofertas,
con las reglas reales que ya decidimos para VAMO.»

## 0:20 – 1:00 | Demo 1: el ejemplo que tú diste
En la terminal, correr `python3 project.py` y escribir, en vivo:
- Distancia: 5 — Duración: 12 — Vehículo: carro
- Perfil: A — Nivel: Básico

Leer el resultado en pantalla:
«Para 5 kilómetros en 12 minutos en carro, la sugerida es Q25,
la comisión al 9 % es Q2,25, al piloto le quedan Q22,75, y las
contraofertas rápidas son Q28, Q33 y Q38.»

## 1:00 – 1:30 | Demo 2: el mismo viaje en perfil B
Volver a correrlo con los mismos datos, perfil B:
«En el perfil B la comisión es 15 % fija para todos los niveles:
Q3,75 de comisión y Q21,25 para el piloto. La sugerida no cambia.»

## 1:30 – 2:15 | Cómo funciona por dentro
«La sugerida es Q3 de base, más Q2,20 por kilómetro, Q0,75 por
minuto y Q2 de servicio, redondeada arriba al quetzal entero,
y nunca baja del mínimo del vehículo: Q14 carro y pickup, Q8 moto,
Q7 tuc-tuc. Con 5 y 12 da Q25,00, es decir Q25 exactos.
La comisión conserva sus centavos, como en la billetera real:
Q18 al 9 % es Q1,62, no Q2. Y las contraofertas suben 10, 30 y
50 %, redondeando el aumento arriba.
El dinero se calcula con Decimal, nunca con decimales binarios,
para que Q2,20 por 5 sea exactamente Q11. Y si escribo un
vehículo o un nivel que no existe, el programa lo dice y vuelve
a preguntar, no se cae.»

## 2:15 – 2:30 | Cierre
«Lo probé con 5 pruebas automáticas, todas en verde, y las
reglas son las de VAMO, así que en estos ejemplos la calculadora
da lo mismo que el servidor. Gracias.»

## Notas de grabación
- Mostrar la terminal a pantalla completa mientras se corre el
  programa; no hace falta mostrar la cara todo el tiempo.
- Antes de grabar, correr una vez el ejemplo para comprobar que
  sale Q25 / Q2,25 / Q28 / Q33 / Q38 (verificado en local el
  28-nov-2026: la salida es exactamente esa).
- Si algo sale distinto en la grabación, parar y volver a correr:
  el video debe mostrar la salida real, no una editada.
- Al subir el video, poner su URL en el README.md, donde hoy
  dice «Video URL: (to be added)».
