class ManejadorMemoria:
    RANGOS_BASE = {
        'global_entero':   (1000, 1999),
        'global_flotante': (2000, 2999),
        'local_entero':    (3000, 3999),
        'local_flotante':  (4000, 4999),
        'temp_entero':     (5000, 5999),
        'temp_flotante':   (6000, 6999),
        'temp_booleano':   (7000, 7999),
        'const_entero':    (8000, 8999),
        'const_flotante':  (9000, 9999),
        'const_string':    (10000, 10999),
    }

    def __init__(self):
        self.reset_todo()

    def reset_todo(self):
        self.direcciones = {k: v[0] for k, v in self.RANGOS_BASE.items()}
        self.constantes = {}       # {(valor, tipo): direccion}
        self.mapa_constantes = {}  # {direccion: valor} para la Máquina Virtual

    def pedir_memoria(self, scope, tipo):
        llave = f"{scope}_{tipo}"
        if llave not in self.direcciones:
            raise ValueError(f"Segmento de memoria inválido: {llave}")

        dir_actual = self.direcciones[llave]
        limite_sup = self.RANGOS_BASE[llave][1]
        if dir_actual > limite_sup:
            raise MemoryError(f"Desbordamiento de memoria en segmento '{llave}'")

        self.direcciones[llave] += 1
        return dir_actual

    def obtener_constante(self, valor, tipo):
        llave = (valor, tipo)
        if llave not in self.constantes:
            direccion = self.pedir_memoria('const', tipo)
            self.constantes[llave] = direccion
            self.mapa_constantes[direccion] = valor
        return self.constantes[llave]

    def reset_local(self):
        for llave in ('local_entero', 'local_flotante', 'temp_entero', 'temp_flotante', 'temp_booleano'):
            self.direcciones[llave] = self.RANGOS_BASE[llave][0]

    def conteo_local(self):
        return {
            llave: self.direcciones[llave] - self.RANGOS_BASE[llave][0]
            for llave in ('local_entero', 'local_flotante', 'temp_entero', 'temp_flotante', 'temp_booleano')
        }