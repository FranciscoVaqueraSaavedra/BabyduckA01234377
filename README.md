# Patito: compilador de BabyDuck

Compilador y máquina virtual para **Patito**, una versión en español del lenguaje BabyDuck, hecho en Python con [PLY 3.11](https://www.dabeaz.com/ply/).

Proyecto final de compiladores · Francisco Vaquera Saavedra (A01234377).

## Cómo ejecutarlo

Requiere Python 3. PLY ya viene incluida en la carpeta `ply/`, así que no hace falta instalar nada.

```
python main.py                                  # corre todas las pruebas de tests/
python main.py tests/factorial_recursivo.patito  # corre un programa
python main.py tests/interactivo_leer.patito     # usa leer: escribe 5, luego 8.5 y 9.5
```
