"""
Módulo: ranking.py
Proyecto: Aventura Algorítmica - The Ballad of Nyx
Objetivo: Implementar algoritmos de Ordenamiento (Merge Sort - O(n log n))
          y Búsqueda (Lineal - O(n) y Binaria - O(log n)) para el ranking de partidas.
Nota: Este módulo NO usa input(); solo contiene lógica pura y pruebas en __main__.
"""

# Registro inicial de guerreros previos para que el ranking tenga datos desde el inicio
tabla_ranking = [
    {"nombre": "Selene", "dios": "Artemis", "puntaje": 320, "misiones": 4, "jefes": 1},
    {"nombre": "Orion", "dios": "Apolo", "puntaje": 540, "misiones": 7, "jefes": 2},
    {"nombre": "Hecate", "dios": "Athena", "puntaje": 210, "misiones": 3, "jefes": 0},
    {"nombre": "Perseo", "dios": "Ares", "puntaje": 450, "misiones": 6, "jefes": 1},
    {"nombre": "Casandra", "dios": "Poseidon", "puntaje": 150, "misiones": 2, "jefes": 0},
]


# ==============================================================================
# 1. CÁLCULO Y REGISTRO DE PUNTAJE (Conexión con estado_mundo.py y Nyx)
# ==============================================================================

def calcular_puntaje(salas_visitadas, misiones_completadas, jefes_derrotados, salud_actual):
    """
    Calcula el puntaje real de Nyx con base en su progreso en el mundo.
    Complejidad: O(1).
    """
    salud_valida = max(0, salud_actual)
    return (
        salas_visitadas * 20
        + misiones_completadas * 50
        + jefes_derrotados * 150
        + salud_valida
    )


def registrar_puntaje(nombre, dios, puntaje, misiones_hechas, jefes_derrotados):
    """
    Agrega o actualiza el registro de un jugador en la tabla del ranking.
    Complejidad: O(n) por la verificación de si el jugador ya existe.
    """
    nombre_limpio = str(nombre).strip()
    if not nombre_limpio:
        return None

    nuevo_registro = {
        "nombre": nombre_limpio,
        "dios": dios if dios else "Ninguno",
        "puntaje": max(0, int(puntaje)),
        "misiones": max(0, int(misiones_hechas)),
        "jefes": max(0, int(jefes_derrotados)),
    }

    for i, registro in enumerate(tabla_ranking):
        if registro["nombre"].lower() == nombre_limpio.lower():
            tabla_ranking[i] = nuevo_registro
            return nuevo_registro

    tabla_ranking.append(nuevo_registro)
    return nuevo_registro


# ==============================================================================
# 2. ORDENAMIENTO: MERGE SORT — O(n log n)
# ==============================================================================

def _mezclar(izquierda, derecha, clave, descendente):
    """Combina dos sublistas ya ordenadas en una sola lista ordenada. Complejidad: O(n)."""
    resultado = []
    i = 0
    j = 0

    while i < len(izquierda) and j < len(derecha):
        val_izq = izquierda[i][clave]
        val_der = derecha[j][clave]

        if isinstance(val_izq, str):
            val_izq = val_izq.lower()
            val_der = val_der.lower()

        tomar_izq = val_izq >= val_der if descendente else val_izq <= val_der
        if tomar_izq:
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1

    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def merge_sort_ranking(lista, clave="puntaje", descendente=True):
    """
    Ordena una lista de registros usando Merge Sort (Divide y Conquista).
    Complejidad: O(n log n) en mejor, promedio y peor caso.
    Espacio adicional: O(n).
    """
    if len(lista) <= 1:
        return list(lista)

    medio = len(lista) // 2
    izquierda = merge_sort_ranking(lista[:medio], clave, descendente)
    derecha = merge_sort_ranking(lista[medio:], clave, descendente)

    return _mezclar(izquierda, derecha, clave, descendente)


# ==============================================================================
# 3. BÚSQUEDA: LINEAL O(n) Y BINARIA O(log n)
# ==============================================================================

def busqueda_lineal_jugador(lista, nombre_buscado):
    """
    Busca un jugador por nombre recorriendo la lista elemento por elemento.
    No requiere que la lista esté ordenada.
    Complejidad: O(n). Devuelve el registro o None si no existe.
    """
    objetivo = str(nombre_buscado).strip().lower()
    if not objetivo or not lista:
        return None

    for registro in lista:
        if registro["nombre"].lower() == objetivo:
            return registro
    return None


def busqueda_binaria_puntaje(lista_ordenada_asc, puntaje_objetivo):
    """
    Busca un registro por puntaje exacto usando Búsqueda Binaria.
    REQUISITO: 'lista_ordenada_asc' debe estar ordenada de menor a mayor por 'puntaje'.
    Complejidad: O(log n). Devuelve el registro o None si no existe.
    """
    if not lista_ordenada_asc or not isinstance(puntaje_objetivo, (int, float)):
        return None
    if puntaje_objetivo < 0:
        return None

    izquierda = 0
    derecha = len(lista_ordenada_asc) - 1

    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        puntaje_medio = lista_ordenada_asc[medio]["puntaje"]

        if puntaje_medio == puntaje_objetivo:
            return lista_ordenada_asc[medio]
        elif puntaje_medio < puntaje_objetivo:
            izquierda = medio + 1
        else:
            derecha = medio - 1

    return None


def mostrar_ranking(lista=None):
    """
    Ordena el ranking de mayor a menor con Merge Sort y lo imprime en tabla.
    """
    datos = tabla_ranking if lista is None else lista
    if not datos:
        print("\n[Ranking] No hay registros todavía.")
        return []

    ordenado = merge_sort_ranking(datos, clave="puntaje", descendente=True)
    print("\n=== [RANKING DE GUERREROS - MERGE SORT O(n log n)] ===")
    print(f"  {'Pos':<4} {'Guerrero':<12} {'Dios':<10} {'Puntaje':<8} {'Misiones':<9} {'Jefes'}")
    print("  " + "-" * 54)
    for pos, reg in enumerate(ordenado, 1):
        print(
            f"  {pos:<4} {reg['nombre']:<12} {reg['dios']:<10} "
            f"{reg['puntaje']:<8} {reg['misiones']:<9} {reg['jefes']}"
        )
    print("  " + "-" * 54)
    return ordenado


if __name__ == "__main__":
    print("=== PRUEBAS DE ranking.py ===")
    mostrar_ranking()

    print("\n1. Búsqueda lineal por nombre ('Orion' y 'Inexistente'):")
    print("  Orion      ->", busqueda_lineal_jugador(tabla_ranking, "Orion"))
    print("  Inexistente->", busqueda_lineal_jugador(tabla_ranking, "Inexistente"))

    print("\n2. Búsqueda binaria por puntaje (ordenando primero ascendente con Merge Sort):")
    asc = merge_sort_ranking(tabla_ranking, clave="puntaje", descendente=False)
    print("  Puntaje 450 ->", busqueda_binaria_puntaje(asc, 450))
    print("  Puntaje -10 ->", busqueda_binaria_puntaje(asc, -10))
    print("  Puntaje 999 ->", busqueda_binaria_puntaje(asc, 999))