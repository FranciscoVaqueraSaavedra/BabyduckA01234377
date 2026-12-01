class MaquinaVirtual:
    MAX_RECURSION = 1000

    def __init__(self, cuadruplos, dir_func, memoria):
        self.cuadruplos = cuadruplos
        self.dir_func = dir_func
        self.memoria = memoria
        self.mem_global = {}
        self.mem_constantes = dict(memoria.mapa_constantes)
        # Pila de contextos activos (el fondo es el contexto de principal)
        self.pila_contextos = [{}]
        # Pila de frames en preparación (ERA -> PARAM -> GOSUB)
        self.pila_frames_pendientes = []
        # Pila de direcciones de retorno (IP)
        self.pila_retornos = []
        # Pila con el nombre de cada función en ejecución (paralela a pila_retornos)
        self.pila_funciones = []
        self.buffer_print = []

    def _cast_por_direccion(self, direccion, valor):
        if (1000 <= direccion <= 1999) or (3000 <= direccion <= 3999) or (5000 <= direccion <= 5999):
            return int(valor)
        elif (2000 <= direccion <= 2999) or (4000 <= direccion <= 4999) or (6000 <= direccion <= 6999):
            return float(valor)
        return valor

    @staticmethod
    def _formatear(valor):
        # Los booleanos se muestran con palabras del lenguaje, no como True/False de Python
        if isinstance(valor, bool):
            return "verdadero" if valor else "falso"
        return str(valor)

    def leer_valor(self, direccion):
        if 1000 <= direccion <= 2999:
            if direccion not in self.mem_global:
                raise RuntimeError(f"Error de ejecución: Variable global (dir {direccion}) no inicializada.")
            return self.mem_global[direccion]
        elif 3000 <= direccion <= 7999:
            frame_actual = self.pila_contextos[-1]
            if direccion not in frame_actual:
                raise RuntimeError(f"Error de ejecución: Variable/temporal local (dir {direccion}) no inicializada.")
            return frame_actual[direccion]
        elif 8000 <= direccion <= 10999:
            return self.mem_constantes[direccion]
        else:
            raise RuntimeError(f"Error de ejecución: Dirección inválida {direccion}.")

    def escribir_valor(self, direccion, valor):
        valor = self._cast_por_direccion(direccion, valor)
        if 1000 <= direccion <= 2999:
            self.mem_global[direccion] = valor
        elif 3000 <= direccion <= 7999:
            self.pila_contextos[-1][direccion] = valor
        else:
            raise RuntimeError(f"Error de ejecución: No se puede escribir en dirección {direccion}.")

    def ejecutar(self):
        ip = 0
        total = len(self.cuadruplos)

        while ip < total:
            op, izq, der, res = self.cuadruplos[ip]

            if op == '+':
                self.escribir_valor(res, self.leer_valor(izq) + self.leer_valor(der))
                ip += 1
            elif op == '-':
                self.escribir_valor(res, self.leer_valor(izq) - self.leer_valor(der))
                ip += 1
            elif op == '*':
                self.escribir_valor(res, self.leer_valor(izq) * self.leer_valor(der))
                ip += 1
            elif op == '/':
                divisor = self.leer_valor(der)
                if divisor == 0:
                    raise ZeroDivisionError("Error de ejecución: División entre cero.")
                self.escribir_valor(res, self.leer_valor(izq) / divisor)
                ip += 1
            elif op == '<':
                self.escribir_valor(res, self.leer_valor(izq) < self.leer_valor(der))
                ip += 1
            elif op == '>':
                self.escribir_valor(res, self.leer_valor(izq) > self.leer_valor(der))
                ip += 1
            elif op == '==':
                self.escribir_valor(res, self.leer_valor(izq) == self.leer_valor(der))
                ip += 1
            elif op == '!=':
                self.escribir_valor(res, self.leer_valor(izq) != self.leer_valor(der))
                ip += 1
            elif op == '=':
                self.escribir_valor(res, self.leer_valor(izq))
                ip += 1
            elif op == 'GOTO':
                ip = res
            elif op == 'GOTOF':
                if not self.leer_valor(izq):
                    ip = res
                else:
                    ip += 1
            elif op == 'PRINT':
                self.buffer_print.append(self._formatear(self.leer_valor(res)))
                ip += 1
            elif op == 'PRINT_NL':
                print(" ".join(self.buffer_print))
                self.buffer_print.clear()
                ip += 1
            elif op == 'READ':
                entrada = input("> ").strip()
                es_entero = (1000 <= res <= 1999) or (3000 <= res <= 3999)
                try:
                    valor = int(entrada) if es_entero else float(entrada)
                except ValueError:
                    tipo_esp = "entero" if es_entero else "flotante"
                    raise RuntimeError(
                        f"Error de ejecución: Se esperaba un valor {tipo_esp} en 'leer', se recibió '{entrada}'."
                    )
                self.escribir_valor(res, valor)
                ip += 1
            elif op == 'ERA':
                self.pila_frames_pendientes.append({})
                ip += 1
            elif op == 'PARAM':
                valor = self.leer_valor(izq)
                valor = self._cast_por_direccion(res, valor)
                self.pila_frames_pendientes[-1][res] = valor
                ip += 1
            elif op == 'GOSUB':
                if len(self.pila_contextos) >= self.MAX_RECURSION:
                    raise RecursionError(f"Error de ejecución: Límite de recursión alcanzado al llamar a '{izq}'.")
                nuevo_frame = self.pila_frames_pendientes.pop()
                self.pila_contextos.append(nuevo_frame)
                self.pila_retornos.append(ip + 1)
                self.pila_funciones.append(izq)
                ip = res
            elif op == 'RETURN':
                valor = self.leer_valor(izq)
                self.escribir_valor(res, valor)
                self.pila_contextos.pop()
                self.pila_funciones.pop()
                ip = self.pila_retornos.pop()
            elif op == 'ENDFUNC':
                nombre = self.pila_funciones.pop()
                func = self.dir_func.obtener_funcion(nombre)
                if func is not None and func['tipo'] != 'vacio':
                    raise RuntimeError(
                        f"Error de ejecución: La función '{nombre}' de tipo {func['tipo']} terminó sin ejecutar 'regresa'."
                    )
                self.pila_contextos.pop()
                ip = self.pila_retornos.pop()
            else:
                raise RuntimeError(f"Error de ejecución: Operador desconocido '{op}' en cuádruplo {ip}.")