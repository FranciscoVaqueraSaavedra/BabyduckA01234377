SEMANTIC_CUBE = {
    # Suma
    ('entero', 'entero', '+'): 'entero',
    ('flotante', 'flotante', '+'): 'flotante',
    ('entero', 'flotante', '+'): 'flotante',
    ('flotante', 'entero', '+'): 'flotante',

    # Resta
    ('entero', 'entero', '-'): 'entero',
    ('flotante', 'flotante', '-'): 'flotante',
    ('entero', 'flotante', '-'): 'flotante',
    ('flotante', 'entero', '-'): 'flotante',

    # Multiplicación
    ('entero', 'entero', '*'): 'entero',
    ('flotante', 'flotante', '*'): 'flotante',
    ('entero', 'flotante', '*'): 'flotante',
    ('flotante', 'entero', '*'): 'flotante',

    # División
    ('entero', 'entero', '/'): 'flotante',
    ('flotante', 'flotante', '/'): 'flotante',
    ('entero', 'flotante', '/'): 'flotante',
    ('flotante', 'entero', '/'): 'flotante',

    # Relacionales
    ('entero', 'entero', '<'): 'booleano',
    ('flotante', 'flotante', '<'): 'booleano',
    ('entero', 'flotante', '<'): 'booleano',
    ('flotante', 'entero', '<'): 'booleano',

    ('entero', 'entero', '>'): 'booleano',
    ('flotante', 'flotante', '>'): 'booleano',
    ('entero', 'flotante', '>'): 'booleano',
    ('flotante', 'entero', '>'): 'booleano',

    ('entero', 'entero', '=='): 'booleano',
    ('flotante', 'flotante', '=='): 'booleano',
    ('entero', 'flotante', '=='): 'booleano',
    ('flotante', 'entero', '=='): 'booleano',

    ('entero', 'entero', '!='): 'booleano',
    ('flotante', 'flotante', '!='): 'booleano',
    ('entero', 'flotante', '!='): 'booleano',
    ('flotante', 'entero', '!='): 'booleano',

    # Asignación
    ('entero', 'entero', '='): 'entero',
    ('flotante', 'flotante', '='): 'flotante',
    ('flotante', 'entero', '='): 'flotante',
}


def consultar_cubo(tipo_izq, tipo_der, operador):
    return SEMANTIC_CUBE.get((tipo_izq, tipo_der, operador), 'Error')