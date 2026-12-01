import glob
import os
import sys
from parser import compilar
from maquina_virtual import MaquinaVirtual


def ejecutar_archivo(ruta):
    print(f"=== {os.path.basename(ruta)} ===")
    with open(ruta, 'r', encoding='utf-8') as f:
        codigo = f.read()

    resultado = compilar(codigo)

    if resultado['exito']:
        print("Compilación exitosa.")
        print("--- CUÁDRUPLOS ---")
        for i, cuad in enumerate(resultado['cuadruplos']):
            print(f"  {i}: {cuad}")
        print("--- EJECUCIÓN ---")
        try:
            vm = MaquinaVirtual(
                resultado['cuadruplos'],
                resultado['dir_func'],
                resultado['memoria'],
            )
            vm.ejecutar()
        except Exception as err:
            print(err)
    else:
        print("Compilación fallida (se detectaron errores).")
    print()


def main():
    if len(sys.argv) > 1:
        ejecutar_archivo(sys.argv[1])
    else:
        archivos = sorted(glob.glob(os.path.join('tests', '*.patito')))
        if not archivos:
            print("No se encontraron archivos .patito en la carpeta tests/")
            return
        interactivos = []
        for ruta in archivos:
            if os.path.basename(ruta).startswith('interactivo_'):
                interactivos.append(ruta)
                continue
            ejecutar_archivo(ruta)

        if interactivos:
            print("=== PRUEBAS INTERACTIVAS (con leer) ===")
            for ruta in interactivos:
                print(f"Ejecutar manualmente con: python main.py {ruta}")


if __name__ == '__main__':
    main()