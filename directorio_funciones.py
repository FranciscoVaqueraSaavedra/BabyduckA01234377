from tabla_variables import TablaVariables


class DirectorioFunciones:
    def __init__(self):
        self.funciones = {}

    def agregar_funcion(self, nombre, tipo_retorno):
        if nombre in self.funciones:
            raise ValueError(f"Error semántico: Función '{nombre}' ya fue declarada.")
        self.funciones[nombre] = {
            'tipo': tipo_retorno,
            'parametros': [],       # Lista de tipos de parámetros en orden
            'dir_parametros': [],   # Direcciones virtuales locales de cada parámetro
            'dir_retorno': None,    # Dirección global para guardar el valor de retorno
            'inicio': None,         # Índice de cuádruplo donde inicia la función
            'recursos': {},         # Conteo de variables locales y temporales
            'vars': TablaVariables(),
        }

    def obtener_funcion(self, nombre):
        return self.funciones.get(nombre)

    def buscar_variable(self, nombre_var, ambito_actual, ambito_global):
        if ambito_actual in self.funciones:
            var_local = self.funciones[ambito_actual]['vars'].buscar(nombre_var)
            if var_local is not None:
                return var_local
        if ambito_global in self.funciones:
            return self.funciones[ambito_global]['vars'].buscar(nombre_var)
        return None