import ply.lex as lex

reserved = {
    'programa': 'F_PROGRAMA',
    'principal': 'F_PRINCIPAL',
    'fin': 'F_FIN',
    'variable': 'F_VARIABLE',
    'entero': 'F_ENTERO',
    'flotante': 'F_FLOTANTE',
    'vacio': 'F_VACIO',
    'imprimir': 'F_IMPRIMIR',
    'mientras': 'F_MIENTRAS',
    'hacer': 'F_HACER',
    'si': 'F_SI',
    'sino': 'F_SINO',
    'leer': 'F_LEER',
    'regresa': 'F_REGRESA',
}

tokens = [
    'F_ID', 'F_CTE_ENTERA', 'F_CTE_FLOTANTE', 'F_CTE_STRING',
    'F_SUMA', 'F_RESTA', 'F_MULTIPLICACION', 'F_DIVISION',
    'F_MAYOR_QUE', 'F_MENOR_QUE', 'F_IGUAL_A', 'F_DIFERENTE_DE', 'F_ASIGNACION',
    'F_PAREN_IZQ', 'F_PAREN_DER', 'F_LLAVE_IZQ', 'F_LLAVE_DER',
    'F_PYC', 'F_DOS_PUNTOS', 'F_COMA',
] + list(reserved.values())


class MiLexer:
    tokens = tokens

    def __init__(self):
        self.hubo_error = False
        self.lexer = None

    # Tokens simples
    t_F_SUMA           = r'\+'
    t_F_RESTA          = r'-'
    t_F_MULTIPLICACION = r'\*'
    t_F_DIVISION       = r'/'
    t_F_MAYOR_QUE      = r'>'
    t_F_MENOR_QUE      = r'<'
    t_F_ASIGNACION     = r'='
    t_F_PAREN_IZQ      = r'\('
    t_F_PAREN_DER      = r'\)'
    t_F_LLAVE_IZQ      = r'\{'
    t_F_LLAVE_DER      = r'\}'
    t_F_PYC            = r';'
    t_F_DOS_PUNTOS     = r':'
    t_F_COMA           = r','
    t_F_CTE_STRING     = r'"[^"\n]*"'

    # Reglas complejas (se evalúan antes que los tokens simples)
    def t_F_IGUAL_A(self, t):
        r'=='
        return t

    def t_F_DIFERENTE_DE(self, t):
        r'!='
        return t

    def t_F_CTE_FLOTANTE(self, t):
        r'[0-9]+\.[0-9]+'
        t.value = float(t.value)
        return t

    def t_F_CTE_ENTERA(self, t):
        r'[0-9]+'
        t.value = int(t.value)
        return t

    def t_F_ID(self, t):
        r'[a-zA-Z][a-zA-Z0-9_]*'
        t.type = reserved.get(t.value, 'F_ID')
        return t

    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    t_ignore = ' \t\r'

    def t_error(self, t):
        print(f"Error Léxico: Caracter ilegal '{t.value[0]}' en línea {t.lineno}")
        self.hubo_error = True
        t.lexer.skip(1)

    def build(self, **kwargs):
        self.lexer = lex.lex(module=self, **kwargs)
        return self.lexer

    def reset(self):
        self.hubo_error = False
        if self.lexer:
            self.lexer.lineno = 1