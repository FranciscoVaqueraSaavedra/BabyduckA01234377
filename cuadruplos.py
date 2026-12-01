from semantic_cube import consultar_cubo


class GeneradorCuadruplos:
    def __init__(self, memoria):
        self.memoria = memoria
        self.reset()

    def reset(self):
        self.PilaO = []
        self.PType = []
        self.PilaOper = []
        self.PJump = []
        self.Cuadruplos = []
        self.hubo_error = False

    def generar(self, operador, op_izq, op_der, resultado):
        self.Cuadruplos.append((operador, op_izq, op_der, resultado))
        return len(self.Cuadruplos) - 1

    def rellenar(self, indice_cuadruplo, destino):
        op, izq, der, _ = self.Cuadruplos[indice_cuadruplo]
        self.Cuadruplos[indice_cuadruplo] = (op, izq, der, destino)

    def siguiente_indice(self):
        return len(self.Cuadruplos)

    def generar_aritmetico(self):
        operador = self.PilaOper.pop()
        oper_der = self.PilaO.pop()
        tipo_der = self.PType.pop()
        oper_izq = self.PilaO.pop()
        tipo_izq = self.PType.pop()

        if tipo_izq == 'Error' or tipo_der == 'Error':
            self.PilaO.append(None)
            self.PType.append('Error')
            return

        tipo_res = consultar_cubo(tipo_izq, tipo_der, operador)
        if tipo_res == 'Error':
            print(f"Error semántico: Operación incompatible '{tipo_izq}' {operador} '{tipo_der}'.")
            self.hubo_error = True
            self.PilaO.append(None)
            self.PType.append('Error')
            return

        dir_temp = self.memoria.pedir_memoria('temp', tipo_res)
        self.generar(operador, oper_izq, oper_der, dir_temp)
        self.PilaO.append(dir_temp)
        self.PType.append(tipo_res)