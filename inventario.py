"""
Módulo: inventario.py
Objetivo: Gestionar la estructura lineal (lista) del inventario de Nyx.
Cumple con el requisito base de la asignatura CS2001 (listas, ordenamiento y búsqueda).
Contiene las funciones modulares para agregar, usar, descartar, ordenar y buscar objetos.
"""

import historial  # Conectamos el inventario con la Pila de historial


def Add_item_to_inventory(inventory, item, max_capacity):
    if len(inventory) >= max_capacity:
        print("Inventory is full! Cannot add more items.")
        return
    inventory.append(item)
    print(f"{item} has been added to your inventory.")

    # Registramos la acción (O(1)) en la Pila
    historial.registrar_accion("recoger", {"item": item})

    return inventory


def use_item(inventory, Nyx, items, Gods):
    if not inventory:
        print("Your inventory is empty!")
        return
    print("\nInventory:")
    for idx, item in enumerate(inventory, 1):
        print(f"{idx}. {item}")
    choice = input("Select an item to use (or type 'cancel' to go back): ")
    if choice.lower() == 'cancel':
        return
    try:
        choice_idx = int(choice) - 1
        if 0 <= choice_idx < len(inventory):
            item = inventory[choice_idx]
            print(f"You used {item}!")
            if item in items:
                effect = items[item]["effect"]
                value = items[item]["value"]
                if effect == "heal":
                    Nyx["health"] += value
                    print(f"Nyx healed for {value} health! Current Health: {Nyx['health']}")
                elif effect == "restore_mp":
                    Nyx["mp"] += value
                    print(f"Nyx restored {value} MP! Current MP: {Nyx['mp']}")
                elif effect == "buff":
                    Gods[Nyx["ally_god"]]["damage"] += value
                    print(f"Nyx's attack power increased by {value}! Current Damage: {Gods[Nyx['ally_god']]['damage']}")
                elif effect == "heal_and_mp":
                    Nyx["health"] += value
                    Nyx["mp"] += value
                    print(f"Nyx restored {value} health and {value} MP! Health: {Nyx['health']} | MP: {Nyx['mp']}")
            inventory.pop(choice_idx)
            # Nota: Usar un objeto no se registra en el historial por diseño.
        else:
            print("Invalid selection.")
    except ValueError:
        print("Invalid input. Please enter a number.")


def throw_item(inventory):
    if not inventory:
        print("Your inventory is empty!")
        return

    # Hacemos una copia exacta del inventario y la apilamos ANTES de borrarlo
    historial.registrar_accion("tirar_todo", {"inventario_previo": inventory.copy()})

    print("You throw all items in your inventory away!")
    inventory.clear()


# ==============================================================================
# ORDENAMIENTO Y BÚSQUEDA EN EL INVENTARIO (Insertion Sort, Lineal y Binaria)
# ==============================================================================

def ordenar_inventario_insercion(inventory):
    """
    Ordena alfabéticamente la lista del inventario in-place usando Insertion Sort.
    Ideal para listas pequeñas (capacidad máxima 5).
    Complejidad: O(n^2) peor caso, O(n) mejor caso (ya ordenado). Espacio: O(1).
    """
    for i in range(1, len(inventory)):
        actual = inventory[i]
        j = i - 1
        while j >= 0 and inventory[j].lower() > actual.lower():
            inventory[j + 1] = inventory[j]
            j -= 1
        inventory[j + 1] = actual
    return inventory


def buscar_item_lineal(inventory, item_buscado):
    """
    Busca un objeto en el inventario recorriendo uno por uno (Búsqueda Lineal).
    No requiere que el inventario esté ordenado.
    Complejidad: O(n). Devuelve la lista de índices donde aparece el objeto.
    """
    objetivo = str(item_buscado).strip().lower()
    if not objetivo or not inventory:
        return []

    posiciones = []
    for idx, item in enumerate(inventory):
        if item.lower() == objetivo:
            posiciones.append(idx)
    return posiciones


def buscar_item_binaria(inventario_ordenado, item_buscado):
    """
    Busca un objeto usando Búsqueda Binaria.
    REQUISITO: 'inventario_ordenado' debe estar ordenado alfabéticamente.
    Complejidad: O(log n). Devuelve el índice encontrado o -1 si no existe.
    """
    objetivo = str(item_buscado).strip().lower()
    if not objetivo or not inventario_ordenado:
        return -1

    izquierda = 0
    derecha = len(inventario_ordenado) - 1

    while izquierda <= derecha:
        medio = (izquierda + derecha) // 2
        actual = inventario_ordenado[medio].lower()

        if actual == objetivo:
            return medio
        elif actual < objetivo:
            izquierda = medio + 1
        else:
            derecha = medio - 1

    return -1


if __name__ == "__main__":
    print("=== PRUEBAS DE inventario.py ===")
    prueba_inv = ["herbs", "strength_elixir", "ginsing", "fungi", "herbs"]
    print("Inventario original:", prueba_inv)

    print("\n1. Búsqueda lineal ('herbs' y 'espada'):")
    print("  Posiciones de 'herbs' :", buscar_item_lineal(prueba_inv, "herbs"))
    print("  Posiciones de 'espada':", buscar_item_lineal(prueba_inv, "espada"))

    print("\n2. Ordenamiento por inserción (Insertion Sort):")
    ordenar_inventario_insercion(prueba_inv)
    print("  Inventario ordenado   :", prueba_inv)

    print("\n3. Búsqueda binaria sobre inventario ordenado:")
    print("  Índice de 'ginsing'   :", buscar_item_binaria(prueba_inv, "ginsing"))
    print("  Índice de 'espada'    :", buscar_item_binaria(prueba_inv, "espada"))
    print("  Índice de '' (vacío)  :", buscar_item_binaria(prueba_inv, ""))