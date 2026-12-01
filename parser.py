import ply.yacc as yacc
from lexer import tokens, MiLexer  # pyright: ignore[reportUnusedImport]
from semantic_cube import consultar_cubo
from cuadruplos import GeneradorCuadruplos
from memoria import ManejadorMemoria
from directorio_funciones import DirectorioFunciones

# Instancias activas por compilación
memoria = ManejadorMemoria()
gen = GeneradorCuadruplos(memoria)
dir_func = DirectorioFunciones()
mi_lexer = MiLexer()
lexer = mi_lexer.build()

ambito_global = None
ambito_actual = None
idx_goto_main = None
pila_llamadas = []


class ErrorSintactico(Exception):
    pass


# --- PROGRAMA Y VARIABLES ---

def p_programa(p):
    '''programa : F_PROGRAMA F_ID pn_prog_inicio F_PYC vars funcs F_PRINCIPAL pn_main_inicio body F_FIN'''


def p_pn_prog_inicio(p):
    '''pn_prog_inicio :'''
    global ambito_global, ambito_actual, idx_goto_main
    nombre_prog = p[-1]
    ambito_global = nombre_prog
    ambito_actual = nombre_prog
    try:
        dir_func.agregar_funcion(nombre_prog, 'programa')
    except ValueError as err:
        print(err)
        gen.hubo_error = True
    # Cuádruplo 0: salto inicial hacia principal
    idx_goto_main = gen.generar('GOTO', None, None, '_')


def p_pn_main_inicio(p):
    '''pn_main_inicio :'''
    global ambito_actual
    ambito_actual = ambito_global
    memoria.reset_local()
    inicio_main = gen.siguiente_indice()
    gen.rellenar(idx_goto_main, inicio_main)
    func_prog = dir_func.obtener_funcion(ambito_global)
    if func_prog:
        func_prog['inicio'] = inicio_main


def p_vars(p):
    '''vars : F_VARIABLE vars_list
            | empty'''


def p_vars_list(p):
    '''vars_list : var_decl vars_list
                 | empty'''


def p_var_decl(p):
    '''var_decl : F_ID id_list F_DOS_PUNTOS type F_PYC'''
    nombres = [p[1]] + p[2]
    tipo = p[4]
    scope = 'global' if ambito_actual == ambito_global else 'local'
    func_actual = dir_func.obtener_funcion(ambito_actual)
    if func_actual is None:
        return
    tabla = func_actual['vars']

    for nombre in nombres:
        try:
            direccion = memoria.pedir_memoria(scope, tipo)
            tabla.agregar(nombre, tipo, direccion)
        except (ValueError, MemoryError) as err:
            print(err)
            gen.hubo_error = True


def p_id_list(p):
    '''id_list : F_COMA F_ID id_list
               | empty'''
    if len(p) == 4:
        p[0] = [p[2]] + p[3]
    else:
        p[0] = []


def p_type(p):
    '''type : F_ENTERO
            | F_FLOTANTE'''
    p[0] = p[1]


# --- DECLARACIÓN DE FUNCIONES ---

def p_funcs(p):
    '''funcs : func funcs
             | empty'''


def p_func(p):
    '''func : func_type F_ID pn_func_inicio F_PAREN_IZQ params F_PAREN_DER vars pn_func_body body pn_func_fin F_PYC'''


def p_func_type(p):
    '''func_type : F_VACIO
                 | type'''
    p[0] = p[1]


def p_pn_func_inicio(p):
    '''pn_func_inicio :'''
    global ambito_actual
    tipo_retorno = p[-2]
    nombre_func = p[-1]
    ambito_actual = nombre_func
    memoria.reset_local()

    try:
        dir_func.agregar_funcion(nombre_func, tipo_retorno)
        if tipo_retorno != 'vacio':
            dir_ret = memoria.pedir_memoria('global', tipo_retorno)
            dir_func.obtener_funcion(nombre_func)['dir_retorno'] = dir_ret
    except (ValueError, MemoryError) as err:
        print(err)
        gen.hubo_error = True


def p_params(p):
    '''params : F_ID F_DOS_PUNTOS type params_list
              | empty'''
    if len(p) == 5:
        lista_params = [(p[1], p[3])] + p[4]
        func_actual = dir_func.obtener_funcion(ambito_actual)
        if func_actual is None:
            return
        for nombre, tipo in lista_params:
            try:
                dir_param = memoria.pedir_memoria('local', tipo)
                func_actual['vars'].agregar(nombre, tipo, dir_param)
                func_actual['parametros'].append(tipo)
                func_actual['dir_parametros'].append(dir_param)
            except (ValueError, MemoryError) as err:
                print(err)
                gen.hubo_error = True


def p_params_list(p):
    '''params_list : F_COMA F_ID F_DOS_PUNTOS type params_list
                   | empty'''
    if len(p) == 6:
        p[0] = [(p[2], p[4])] + p[5]
    else:
        p[0] = []


def p_pn_func_body(p):
    '''pn_func_body :'''
    func_actual = dir_func.obtener_funcion(ambito_actual)
    if func_actual is not None:
        func_actual['inicio'] = gen.siguiente_indice()


def p_pn_func_fin(p):
    '''pn_func_fin :'''
    global ambito_actual
    func_actual = dir_func.obtener_funcion(ambito_actual)
    if func_actual is not None:
        func_actual['recursos'] = memoria.conteo_local()
    gen.generar('ENDFUNC', None, None, None)
    memoria.reset_local()
    ambito_actual = ambito_global


# --- CUERPO Y ESTATUTOS ---

def p_body(p):
    '''body : F_LLAVE_IZQ statements F_LLAVE_DER'''


def p_statements(p):
    '''statements : statement statements
                  | empty'''


def p_statement(p):
    '''statement : assign
                 | condition
                 | cycle
                 | f_call F_PYC
                 | print_stmt
                 | read_stmt
                 | return_stmt'''


def p_assign(p):
    '''assign : F_ID F_ASIGNACION pn_push_oper expresion pn_assign_quad F_PYC'''


def p_pn_assign_quad(p):
    '''pn_assign_quad :'''
    if gen.PilaOper and gen.PilaOper[-1] == '=':
        operador = gen.PilaOper.pop()
        resultado = gen.PilaO.pop()
        tipo_res = gen.PType.pop()
        id_destino = p[-4]

        var = dir_func.buscar_variable(id_destino, ambito_actual, ambito_global)
        if var is None:
            print(f"Error semántico: Variable '{id_destino}' no declarada.")
            gen.hubo_error = True
            return

        if tipo_res == 'Error':
            return

        tipo_final = consultar_cubo(var['tipo'], tipo_res, '=')
        if tipo_final == 'Error':
            print(f"Error semántico: Asignación incompatible '{var['tipo']}' = '{tipo_res}' en '{id_destino}'.")
            gen.hubo_error = True
        else:
            gen.generar(operador, resultado, None, var['direccion'])


# --- CONDICIONALES ---

def p_condition(p):
    '''condition : F_SI F_PAREN_IZQ expresion F_PAREN_DER pn_if_1 body else_opt pn_if_3 F_PYC'''


def p_else_opt(p):
    '''else_opt : F_SINO pn_if_2 body
                | empty'''


def p_pn_if_1(p):
    '''pn_if_1 :'''
    resultado = gen.PilaO.pop()
    tipo_cond = gen.PType.pop()
    if tipo_cond != 'booleano' and tipo_cond != 'Error':
        print(f"Error semántico: La condición de 'si' debe ser booleana, se recibió '{tipo_cond}'.")
        gen.hubo_error = True
    idx = gen.generar('GOTOF', resultado, None, '_')
    gen.PJump.append(idx)


def p_pn_if_2(p):
    '''pn_if_2 :'''
    idx_goto = gen.generar('GOTO', None, None, '_')
    falso_pendiente = gen.PJump.pop()
    gen.PJump.append(idx_goto)
    gen.rellenar(falso_pendiente, gen.siguiente_indice())


def p_pn_if_3(p):
    '''pn_if_3 :'''
    fin_pendiente = gen.PJump.pop()
    gen.rellenar(fin_pendiente, gen.siguiente_indice())


# --- CICLOS ---

def p_cycle(p):
    '''cycle : F_MIENTRAS pn_while_1 F_PAREN_IZQ expresion F_PAREN_DER pn_while_2 F_HACER body pn_while_3 F_PYC'''


def p_pn_while_1(p):
    '''pn_while_1 :'''
    gen.PJump.append(gen.siguiente_indice())


def p_pn_while_2(p):
    '''pn_while_2 :'''
    resultado = gen.PilaO.pop()
    tipo_cond = gen.PType.pop()
    if tipo_cond != 'booleano' and tipo_cond != 'Error':
        print(f"Error semántico: La condición de 'mientras' debe ser booleana, se recibió '{tipo_cond}'.")
        gen.hubo_error = True
    idx = gen.generar('GOTOF', resultado, None, '_')
    gen.PJump.append(idx)


def p_pn_while_3(p):
    '''pn_while_3 :'''
    falso_pendiente = gen.PJump.pop()
    retorno_ciclo = gen.PJump.pop()
    gen.generar('GOTO', None, None, retorno_ciclo)
    gen.rellenar(falso_pendiente, gen.siguiente_indice())


# --- ENTRADA, SALIDA, RETORNO Y LLAMADAS ---

def p_print_stmt(p):
    '''print_stmt : F_IMPRIMIR F_PAREN_IZQ print_item print_list F_PAREN_DER F_PYC'''
    gen.generar('PRINT_NL', None, None, None)


def p_print_item_expr(p):
    '''print_item : expresion'''
    valor = gen.PilaO.pop()
    gen.PType.pop()
    gen.generar('PRINT', None, None, valor)


def p_print_item_str(p):
    '''print_item : F_CTE_STRING'''
    texto = p[1][1:-1]
    dir_str = memoria.obtener_constante(texto, 'string')
    gen.generar('PRINT', None, None, dir_str)


def p_print_list(p):
    '''print_list : F_COMA print_item print_list
                  | empty'''


def p_read_stmt(p):
    '''read_stmt : F_LEER F_PAREN_IZQ F_ID id_list F_PAREN_DER F_PYC'''
    nombres = [p[3]] + p[4]
    for nombre in nombres:
        var = dir_func.buscar_variable(nombre, ambito_actual, ambito_global)
        if var is None:
            print(f"Error semántico: Variable '{nombre}' no declarada en 'leer'.")
            gen.hubo_error = True
        else:
            gen.generar('READ', None, None, var['direccion'])


def p_return_stmt(p):
    '''return_stmt : F_REGRESA expresion F_PYC'''
    val_dir = gen.PilaO.pop()
    val_tipo = gen.PType.pop()
    func = dir_func.obtener_funcion(ambito_actual)

    if func is None or ambito_actual == ambito_global or func['tipo'] == 'vacio':
        print(f"Error semántico: 'regresa' no permitido en '{ambito_actual}'.")
        gen.hubo_error = True
        return

    if val_tipo == 'Error':
        return

    if consultar_cubo(func['tipo'], val_tipo, '=') == 'Error':
        print(f"Error semántico: Retorno incompatible en '{ambito_actual}': se esperaba '{func['tipo']}', se recibió '{val_tipo}'.")
        gen.hubo_error = True
        return

    gen.generar('RETURN', val_dir, None, func['dir_retorno'])


def p_f_call(p):
    '''f_call : F_ID F_PAREN_IZQ pn_call_init expr_list F_PAREN_DER'''
    # Quitar fondo falso de la llamada
    if gen.PilaOper and gen.PilaOper[-1] == '(':
        gen.PilaOper.pop()

    llamada = pila_llamadas.pop()
    if not llamada['valido']:
        p[0] = (None, 'Error')
        return

    func = dir_func.obtener_funcion(llamada['nombre'])
    esperados = len(func['parametros'])
    if llamada['k'] != esperados:
        print(f"Error semántico: La función '{llamada['nombre']}' espera {esperados} parámetro(s), recibió {llamada['k']}.")
        gen.hubo_error = True
        p[0] = (None, 'Error')
        return

    gen.generar('GOSUB', llamada['nombre'], None, func['inicio'])

    if func['tipo'] != 'vacio':
        dir_temp = memoria.pedir_memoria('temp', func['tipo'])
        gen.generar('=', func['dir_retorno'], None, dir_temp)
        p[0] = (dir_temp, func['tipo'])
    else:
        p[0] = (None, 'vacio')


def p_pn_call_init(p):
    '''pn_call_init :'''
    nombre_func = p[-2]
    func = dir_func.obtener_funcion(nombre_func)

    # Fondo falso para aislar expresiones dentro de los argumentos
    gen.PilaOper.append('(')

    if func is None or func['tipo'] == 'programa':
        print(f"Error semántico: Función '{nombre_func}' no declarada.")
        gen.hubo_error = True
        pila_llamadas.append({'nombre': nombre_func, 'valido': False, 'k': 0})
        return

    gen.generar('ERA', None, None, nombre_func)
    pila_llamadas.append({'nombre': nombre_func, 'valido': True, 'k': 0})


def p_expr_list(p):
    '''expr_list : expresion pn_call_arg expr_list_tail
                 | empty'''


def p_expr_list_tail(p):
    '''expr_list_tail : F_COMA expresion pn_call_arg expr_list_tail
                      | empty'''


def p_pn_call_arg(p):
    '''pn_call_arg :'''
    arg_dir = gen.PilaO.pop()
    arg_tipo = gen.PType.pop()
    llamada = pila_llamadas[-1]

    if not llamada['valido']:
        return

    func = dir_func.obtener_funcion(llamada['nombre'])
    k = llamada['k']

    if k >= len(func['parametros']):
        print(f"Error semántico: Demasiados argumentos al llamar a '{llamada['nombre']}'.")
        gen.hubo_error = True
    elif arg_tipo != 'Error':
        tipo_esperado = func['parametros'][k]
        dir_param = func['dir_parametros'][k]
        if consultar_cubo(tipo_esperado, arg_tipo, '=') == 'Error':
            print(f"Error semántico: Parámetro {k + 1} de '{llamada['nombre']}' espera '{tipo_esperado}', recibió '{arg_tipo}'.")
            gen.hubo_error = True
        else:
            gen.generar('PARAM', arg_dir, None, dir_param)

    llamada['k'] += 1


# --- EXPRESIONES ---

def p_expresion(p):
    '''expresion : exp relop_opt'''


def p_relop_opt(p):
    '''relop_opt : F_MAYOR_QUE pn_push_oper exp pn_check_relop
                 | F_MENOR_QUE pn_push_oper exp pn_check_relop
                 | F_IGUAL_A pn_push_oper exp pn_check_relop
                 | F_DIFERENTE_DE pn_push_oper exp pn_check_relop
                 | empty'''


def p_exp(p):
    '''exp : termino exp_tail'''


def p_exp_tail(p):
    '''exp_tail : F_SUMA pn_push_oper termino pn_check_exp exp_tail
                | F_RESTA pn_push_oper termino pn_check_exp exp_tail
                | empty'''


def p_termino(p):
    '''termino : factor term_tail'''


def p_term_tail(p):
    '''term_tail : F_MULTIPLICACION pn_push_oper factor pn_check_term term_tail
                 | F_DIVISION pn_push_oper factor pn_check_term term_tail
                 | empty'''


def p_factor(p):
    '''factor : F_PAREN_IZQ pn_push_fondo expresion F_PAREN_DER pn_pop_fondo
              | sign_opt factor_val'''
    if len(p) == 3 and p[1] == '-':
        val = gen.PilaO.pop()
        tipo = gen.PType.pop()
        if tipo in ('entero', 'flotante'):
            dir_cero = memoria.obtener_constante(0, 'entero')
            dir_temp = memoria.pedir_memoria('temp', tipo)
            gen.generar('-', dir_cero, val, dir_temp)
            gen.PilaO.append(dir_temp)
            gen.PType.append(tipo)
        else:
            gen.PilaO.append(val)
            gen.PType.append(tipo)


def p_sign_opt(p):
    '''sign_opt : F_SUMA
                | F_RESTA
                | empty'''
    p[0] = p[1]


def p_factor_val_id(p):
    '''factor_val : F_ID'''
    var = dir_func.buscar_variable(p[1], ambito_actual, ambito_global)
    if var is None:
        print(f"Error semántico: Variable '{p[1]}' no declarada.")
        gen.hubo_error = True
        gen.PilaO.append(None)
        gen.PType.append('Error')
    else:
        gen.PilaO.append(var['direccion'])
        gen.PType.append(var['tipo'])


def p_factor_val_int(p):
    '''factor_val : F_CTE_ENTERA'''
    dir_cte = memoria.obtener_constante(p[1], 'entero')
    gen.PilaO.append(dir_cte)
    gen.PType.append('entero')


def p_factor_val_float(p):
    '''factor_val : F_CTE_FLOTANTE'''
    dir_cte = memoria.obtener_constante(p[1], 'flotante')
    gen.PilaO.append(dir_cte)
    gen.PType.append('flotante')


def p_factor_val_fcall(p):
    '''factor_val : f_call'''
    dir_temp, tipo = p[1]
    if tipo == 'vacio':
        print("Error semántico: No se puede usar una función 'vacio' dentro de una expresión.")
        gen.hubo_error = True
        gen.PilaO.append(None)
        gen.PType.append('Error')
    else:
        gen.PilaO.append(dir_temp)
        gen.PType.append(tipo)


def p_empty(p):
    '''empty :'''
    p[0] = None


# --- PUNTOS NEURÁLGICOS DE OPERADORES ---

def p_pn_push_fondo(p):
    '''pn_push_fondo :'''
    gen.PilaOper.append('(')


def p_pn_pop_fondo(p):
    '''pn_pop_fondo :'''
    if gen.PilaOper and gen.PilaOper[-1] == '(':
        gen.PilaOper.pop()


def p_pn_push_oper(p):
    '''pn_push_oper :'''
    gen.PilaOper.append(p[-1])


def p_pn_check_term(p):
    '''pn_check_term :'''
    if gen.PilaOper and gen.PilaOper[-1] in ['*', '/']:
        gen.generar_aritmetico()


def p_pn_check_exp(p):
    '''pn_check_exp :'''
    if gen.PilaOper and gen.PilaOper[-1] in ['+', '-']:
        gen.generar_aritmetico()


def p_pn_check_relop(p):
    '''pn_check_relop :'''
    if gen.PilaOper and gen.PilaOper[-1] in ['>', '<', '==', '!=']:
        gen.generar_aritmetico()


def p_error(p):
    gen.hubo_error = True
    if p:
        print(f"Error de sintaxis en '{p.value}' (Línea {p.lineno})")
    else:
        print("Error de sintaxis: Fin de archivo inesperado")
    raise ErrorSintactico()


parser = yacc.yacc(write_tables=False, debug=False)


def compilar(codigo):
    global ambito_global, ambito_actual, idx_goto_main
    ambito_global = None
    ambito_actual = None
    idx_goto_main = None
    pila_llamadas.clear()

    gen.reset()
    memoria.reset_todo()
    mi_lexer.reset()
    dir_func.funciones.clear()

    try:
        parser.parse(codigo, lexer=lexer)
    except ErrorSintactico:
        pass

    exito = (not gen.hubo_error) and (not mi_lexer.hubo_error)

    return {
        'exito': exito,
        'cuadruplos': list(gen.Cuadruplos),
        'dir_func': dir_func,
        'memoria': memoria,
    }