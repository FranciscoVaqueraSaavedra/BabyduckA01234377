# Patito: compilador de BabyDuck

Compilador y máquina virtual para **Patito**, una versión en español del lenguaje BabyDuck, hecho en Python con [PLY 3.11](https://www.dabeaz.com/ply/).

Proyecto final de compiladores · Francisco Vaquera Saavedra (A01234377).

## Qué hace

El compilador es de una sola pasada: mientras analiza el programa, revisa la semántica y genera cuádruplos con direcciones virtuales. Al terminar, la máquina virtual ejecuta esos cuádruplos.

- **Análisis léxico** con expresiones regulares (`lexer.py`), con número de línea en los errores.
- **Análisis sintáctico** LALR(1) con PLY (`parser.py`).
- **Análisis semántico** con cubo semántico, tablas de variables y directorio de funciones; reporta todos los errores de una vez.
- **Código intermedio**: cuádruplos con direcciones virtuales en 10 segmentos de memoria.
- **Máquina virtual** con memoria por contextos, que permite funciones con parámetros y recursión.

## El lenguaje

```
programa ejemplo;
variable
    n, r : entero;

entero fact(k : entero)
{
    si (k < 2) {
        regresa 1;
    };
    regresa k * fact(k - 1);
};

principal {
    leer(n);
    r = fact(n);
    imprimir("Factorial:", r);
}
fin
```

| Elemento | Sintaxis |
| --- | --- |
| Tipos | `entero`, `flotante` |
| Variables | `variable a, b : entero;` |
| Funciones | `entero f(x : entero) { ... };` o `vacio f(...) { ... };` |
| Asignación | `x = expresion;` |
| Condición | `si (cond) { ... } sino { ... };` |
| Ciclo | `mientras (cond) hacer { ... };` |
| Entrada y salida | `leer(a, b);` · `imprimir("texto", expresion);` |
| Retorno | `regresa expresion;` |
| Operadores | `+ - * /` · `> < == !=` · signo `-` |

## Cómo ejecutarlo

Requiere Python 3. PLY ya viene incluida en la carpeta `ply/`, así que no hace falta instalar nada.

```
python main.py                                  # corre todas las pruebas de tests/
python main.py tests/factorial_recursivo.patito  # corre un programa
python main.py tests/interactivo_leer.patito     # usa leer: escribe 5, luego 8.5 y 9.5
```

Para cada programa se muestran los cuádruplos generados y después la salida de la ejecución.

## Estructura

| Archivo | Qué hace |
| --- | --- |
| `main.py` | Punto de entrada: compila, muestra los cuádruplos y ejecuta |
| `lexer.py` | Analizador léxico: convierte el texto en tokens |
| `parser.py` | Gramática, puntos neurálgicos y la función `compilar()` |
| `semantic_cube.py` | Cubo semántico: tipo resultante de cada operación |
| `tabla_variables.py` | Variables de un ámbito (tipo y dirección) |
| `directorio_funciones.py` | Funciones del programa y búsqueda local → global |
| `memoria.py` | Asignación de direcciones virtuales y tabla de constantes |
| `cuadruplos.py` | Pilas (PilaO, PType, PilaOper, PJump) y fila de cuádruplos |
| `maquina_virtual.py` | Ejecuta los cuádruplos |
| `ply/` | Librería PLY 3.11 |
| `tests/` | Programas de prueba `.patito` |

## Direcciones virtuales

| Segmento | entero | flotante | booleano | letrero |
| --- | --- | --- | --- | --- |
| Global | 1000–1999 | 2000–2999 | | |
| Local | 3000–3999 | 4000–4999 | | |
| Temporal | 5000–5999 | 6000–6999 | 7000–7999 | |
| Constante | 8000–8999 | 9000–9999 | | 10000–10999 |

## Pruebas

| Archivo | Qué prueba | Resultado |
| --- | --- | --- |
| `tc1_matematico` | Precedencia de operadores | El resultado es 17 |
| `tc2_error_lexico` | Carácter ilegal | Error léxico en la línea 3 |
| `tc3_error_sintactico` | Falta de `;` | Error de sintaxis en la línea 4 |
| `tc4_control_flujo` | `mientras` y `si / sino` | Mayor |
| `tc5_contextos_anidados` | Llamadas anidadas y ámbitos | Paso 1 -> valor: 14 / Paso 2 -> valor: 100 |
| `tc6_flotantes_y_relacionales` | Tipos mixtos, signo, `!=` y `==` | Resultado mixto: 5.5 |
| `tc7_errores_semanticos` | Siete errores semánticos | Los reporta todos y no ejecuta |
| `tc8_division_cero` | Error en ejecución | Error de ejecución: División entre cero |
| `factorial_*` | Factorial cíclico y recursivo | 120 / 720 |
| `fibonacci_*` | Fibonacci cíclico y recursivo | 55 |
| `interactivo_leer` | `leer` con entero y flotantes | Factorial de 5 es: 120 / Promedio: 9.0 |
