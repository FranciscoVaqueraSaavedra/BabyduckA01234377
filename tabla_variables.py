class TablaVariables:
    def __init__(self):
        self.variables = {}

    def agregar(self, nombre, tipo, direccion):
        if nombre in self.variables:
            raise ValueError(f"Error semántico: Variable '{nombre}' declarada dos veces en el mismo ámbito.")
        self.variables[nombre] = {
            'tipo': tipo,
            'direccion': direccion,
        }

    def buscar(self, nombre):
        return self.variables.get(nombre)

    def existe(self, nombre):
        return nombre in self.variables