"""
Módulo: main.py
Objetivo: Archivo central que ensambla el juego e importa todos los submódulos.
Contiene el estado global de Nyx, los enemigos, el sistema de crafteo,
el ranking, la condición de final y el bucle del menú principal.
"""

import time
import random
import inventario
import historial
import eventos
import mazmorra
import estado_mundo
import grafo
import misiones
import ranking

items = {
    "herbs": {"effect": "heal", "value": 10},
    "ginsing": {"effect": "restore_mp", "value": 5},
    "fungi": {"effect": "buff", "value": 3},

    "health_potion": {"effect": "heal", "value": 20},
    "mana_potion": {"effect": "restore_mp", "value": 15},
    "strength_elixir": {"effect": "buff", "value": 5},
    "rejuvenation_flask": {"effect": "heal_and_mp", "value": 15},
}

Nyx = {
    "health": 100,
    "mp": 50,
    "special_cost": 10,
    "ally_god": "",
    "inventory": [],
    "Max_capacity": 5
}

Gods = {
    "Apolo": {"weapon": "solar bow", "element": "fire", "damage": 15, "weakness": "water"},
    "Ares": {"weapon": "spear", "element": "rage", "damage": 20, "weakness": "clear mind"},
    "Athena": {"weapon": "sword", "element": "clear mind", "damage": 10, "weakness": "rage"},
    "Poseidon": {"weapon": "trident", "element": "water", "damage": 12, "weakness": "fire"},
    "Artemis": {"weapon": "bow", "element": "nature", "damage": 14, "weakness": "earth"},
}


def select_ally():
    print("\n--- [Sistema] Selecciona a tu Dios aliado para la batalla ---")
    ally_god = ""
    while ally_god not in Gods:
        ally_god = input("Elige a tu Dios (Apolo, Ares, Athena, Poseidon, Artemis): ").strip().title()
        if ally_god not in Gods:
            print("[Sistema] Opción inválida. Por favor selecciona un Dios válido.")
    print(f"\n[Sistema] ¡Has elegido a {ally_god.capitalize()} como tu aliado!")
    Nyx["ally_god"] = ally_god
    estado_mundo.insertar_o_actualizar_estado("nyx_dios_aliado", ally_god)
    print(f"\n[Historia] El poder de {ally_god.capitalize()} comienza a fluir a través de Nyx. El arma de {ally_god.capitalize()} ({Gods[ally_god]['weapon']}) aparece en sus manos y el elemento {Gods[ally_god]['element']} se desata en su interior, otorgándole una nueva fuerza.")
    time.sleep(2)


def crafting_system():
    recipes = {
        "health_potion": {"herbs": 2},
        "mana_potion": {"ginsing": 2},
        "strength_elixir": {"fungi": 2},
        "rejuvenation_flask": {"herbs": 1, "ginsing": 1}
    }
    recipe_keys = list(recipes.keys())

    print("\n--- [Crafteo] Sistema de Creación ---")
    print("Objetos disponibles para crear:")

    for idx, crafted_item in enumerate(recipe_keys, 1):
        ingredients = recipes[crafted_item]
        reqs = ", ".join([f"{count}x {ing.title()}" for ing, count in ingredients.items()])
        print(f"{idx}) {crafted_item.replace('_', ' ').title()} (Requiere: {reqs})")

    print("\n[Inventario] Tu inventario actual:")
    unique_inv_items = set(Nyx["inventory"])
    for item in unique_inv_items:
        count = Nyx["inventory"].count(item)
        print(f"{item.title()}: {count}")

    opcion_crafteo = input("\nElige el número de la receta a crear (o '0' para cancelar): ").strip()

    try:
        idx_crafteo = int(opcion_crafteo) - 1

        if idx_crafteo == -1:
            print("[Crafteo] Saliendo del menú de creación.")
            return

        if 0 <= idx_crafteo < len(recipe_keys):
            choice = recipe_keys[idx_crafteo]
            can_craft = True
            recipe = recipes[choice]

            for ingredient, required_amount in recipe.items():
                if Nyx["inventory"].count(ingredient) < required_amount:
                    can_craft = False
                    print(f"\n[Crafteo] ¡No tienes suficiente {ingredient.title()}! Necesitas {required_amount}.")
                    break

            if can_craft:
                for ingredient, required_amount in recipe.items():
                    for _ in range(required_amount):
                        Nyx["inventory"].remove(ingredient)

                Nyx["inventory"].append(choice)
                print(f"\n[Crafteo] ¡Éxito! ¡Has creado un {choice.replace('_', ' ').title()}!")

                historial.registrar_accion("craftear", {
                    "item_creado": choice,
                    "ingredientes_gastados": recipe
                })
        else:
            print("[Crafteo] Opción fuera de rango. Por favor elige un número válido.")
    except ValueError:
        print("[Crafteo] Entrada no válida. Debes ingresar el número de la receta.")


def menu_inventario():
    """
    Menú completo de inventario: usar, tirar, ordenar (Insertion Sort)
    y buscar objetos (Búsqueda Lineal y Búsqueda Binaria).
    """
    while True:
        print(f"\n=== [INVENTARIO] ({len(Nyx['inventory'])}/{Nyx['Max_capacity']}): {Nyx['inventory']} ===")
        print("1. Usar un objeto")
        print("2. Tirar todo el inventario")
        print("3. Ordenar inventario alfabéticamente (Insertion Sort)")
        print("4. Buscar objeto (Búsqueda Lineal - O(n))")
        print("5. Buscar objeto (Búsqueda Binaria - O(log n))")
        print("6. Volver al Menú Principal")

        op_inv = input("Elige una opción (1-6): ").strip()

        if op_inv == "1":
            inventario.use_item(Nyx["inventory"], Nyx, items, Gods)
        elif op_inv == "2":
            inventario.throw_item(Nyx["inventory"])
        elif op_inv == "3":
            if not Nyx["inventory"]:
                print("[Inventario] Tu inventario está vacío, nada que ordenar.")
            else:
                inventario.ordenar_inventario_insercion(Nyx["inventory"])
                print(f"[Inventario] Inventario ordenado (Insertion Sort): {Nyx['inventory']}")
        elif op_inv == "4":
            if not Nyx["inventory"]:
                print("[Inventario] Tu inventario está vacío.")
                continue
            buscado = input("Nombre exacto del objeto a buscar (ej. herbs): ").strip()
            posiciones = inventario.buscar_item_lineal(Nyx["inventory"], buscado)
            if posiciones:
                print(f"[Búsqueda Lineal] '{buscado}' encontrado {len(posiciones)} vez/veces en índice(s): {posiciones}.")
            else:
                print(f"[Búsqueda Lineal] El objeto '{buscado or '(vacío)'}' no está en tu inventario.")
        elif op_inv == "5":
            if not Nyx["inventory"]:
                print("[Inventario] Tu inventario está vacío.")
                continue
            buscado = input("Nombre exacto del objeto a buscar (ej. ginsing): ").strip()
            # Requisito de búsqueda binaria: trabajar sobre una lista ordenada
            inventario.ordenar_inventario_insercion(Nyx["inventory"])
            idx = inventario.buscar_item_binaria(Nyx["inventory"], buscado)
            if idx != -1:
                print(f"[Búsqueda Binaria] Inventario ordenado: {Nyx['inventory']}")
                print(f"[Búsqueda Binaria] '{buscado}' encontrado en el índice {idx}.")
            else:
                print(f"[Búsqueda Binaria] El objeto '{buscado or '(vacío)'}' no se encontró.")
        elif op_inv == "6":
            break
        else:
            print("[Inventario] Opción inválida. Ingresa un número del 1 al 6.")


enemies = {
    "fire_fiend": {"health": 30, "damage": 10, "element": "fire", "weakness": "water"},
    "water_zombie": {"health": 20, "damage": 12, "element": "water", "weakness": "nature"},
    "earth_golem": {"health": 50, "damage": 15, "element": "earth", "weakness": "fire"},
    "vengeful_spirit": {"health": 30, "damage": 14, "element": "rage", "weakness": "clear mind"},
    "mind_flayer": {"health": 40, "damage": 20, "element": "clear mind", "weakness": "rage"}
}

spawned_enemies = []


def Enemy_Set_up():
    print("\n--- [Sistema] Configuración de Enemigos ---")
    spawned_enemies.clear()

    try:
        enemy_amount = int(input("¿Contra cuántos enemigos deseas luchar?: ").strip())

        if enemy_amount <= 0:
            print("[Sistema] ¡Cantidad inválida! Debes ingresar un número mayor a 0.")
            return

        enemy_count = 0
        while enemy_count < enemy_amount:
            base_enemy = input(f"Ingresa el nombre del enemigo {enemy_count + 1} (ej. fire_fiend): ").strip().lower().replace(' ', '_')

            if base_enemy in enemies:
                unique_name = f"{base_enemy}_{enemy_count + 1}"
                enemies[unique_name] = enemies[base_enemy].copy()
                spawned_enemies.append(unique_name)
                enemy_count += 1
            else:
                print("[Sistema] Entrada inválida. Nombre de enemigo no reconocido.")
    except ValueError:
        print("[Sistema] Por favor ingresa un número válido.")


def combat_phase():
    active_enemies = [e for e in spawned_enemies if e in enemies and enemies[e]["health"] > 0]

    if not active_enemies:
        return

    print("\n==============================")
    print("    INICIA LA FASE DE COMBATE  ")
    print("==============================")

    eventos.limpiar_turnos()
    eventos.agregar_turno("nyx")
    for enemy in active_enemies:
        eventos.agregar_turno(enemy)

    active_combat = True
    while active_combat:
        turno_actual = eventos.siguiente_turno()

        if turno_actual is None:
            break

        if turno_actual == "nyx":
            print(f"\n--- [Turno] EL TURNO DE NYX ---")
            print(f"Salud: {Nyx['health']} | PM: {Nyx['mp']}")

            vivos = [e for e in active_enemies if enemies[e]["health"] > 0]
            if not vivos:
                print("\n[Combate] ¡Todos los enemigos han sido derrotados! ¡Eres victoriosa!")
                active_combat = False
                break

            print("\n[Combate] Enemigos Activos:")
            for idx, enemy in enumerate(vivos, 1):
                print(f"{idx}) {enemy.capitalize()} (Salud: {enemies[enemy]['health']}, Elemento: {enemies[enemy]['element']})")

            action = input("\nElige tu acción (atacar, defender, usar, huir): ").strip().lower()
            if action == "atacar":
                opcion_objetivo = input("Elige el número del enemigo a atacar: ").strip()

                try:
                    idx_objetivo = int(opcion_objetivo) - 1
                    if 0 <= idx_objetivo < len(vivos):
                        target = vivos[idx_objetivo]

                        attack_type = input("¿Usar ataque normal o especial? ").strip().lower()
                        base_damage = Gods[Nyx["ally_god"]]["damage"]

                        if attack_type == "especial":
                            if Nyx["mp"] >= Nyx["special_cost"]:
                                Nyx["mp"] -= Nyx["special_cost"]
                                print(f"\n[Combate] ¡Nyx canaliza magia de {Gods[Nyx['ally_god']]['element']}! (-{Nyx['special_cost']} PM)")

                                if enemies[target]["weakness"] == Gods[Nyx["ally_god"]]["element"]:
                                    print("[Combate] ¡Es súper efectivo!")
                                    base_damage = int(base_damage * 1.5)
                            else:
                                print("\n[Combate] ¡No tienes suficiente PM! Nyx realiza un ataque normal en su lugar.")

                        enemies[target]["health"] -= base_damage
                        print(f"[Combate] ¡Golpeas a {target.capitalize()} con tu {Gods[Nyx['ally_god']]['weapon']} por {base_damage} de daño!")

                        if enemies[target]["health"] <= 0:
                            print(f"[Combate] ¡{target.capitalize()} ha sido derrotado!")
                            nombre_base = "_".join(target.split("_")[:-1])
                            if estado_mundo.consultar_estado(("jefe", nombre_base), None) is not None:
                                estado_mundo.insertar_o_actualizar_estado(("jefe", nombre_base), "derrotado")
                    else:
                        print("[Combate] Objetivo fuera de rango. ¡Perdiste la concentración y tu turno!")
                except ValueError:
                    print("[Combate] Entrada no válida. ¡Debías ingresar un número! Perdiste tu turno.")

            elif action == "defender":
                print("\n[Combate] Te preparas para resistir el siguiente ataque.")
            elif action == "usar":
                print("\n[Combate] Buscas en tu inventario un objeto para usar...")
                inventario.use_item(Nyx["inventory"], Nyx, items, Gods)
            elif action == "huir":
                print("\n[Combate] ¡Has huido de la batalla de forma cobarde!")
                active_combat = False
                break
            else:
                print("[Combate] Acción no reconocida. ¡Perdiste tu turno por dudar!")

            if active_combat:
                eventos.agregar_turno("nyx")

        else:
            enemy = turno_actual
            if enemies[enemy]["health"] > 0:
                print(f"\n--- [Turno] TURNO DE {enemy.upper()} ---")
                print(f"[Combate] ¡{enemy.capitalize()} ataca a Nyx!")
                Nyx["health"] -= enemies[enemy]["damage"]
                print(f"[Combate] ¡Nyx recibe {enemies[enemy]['damage']} de daño! Salud restante: {Nyx['health']}")

                if Nyx["health"] <= 0:
                    print("\n[Combate] ¡Nyx ha sido derrotada! Fin del juego.")
                    Nyx["health"] = 100
                    print("[Historia] Nyx se despierta de vuelta en el campamento base...")
                    active_combat = False
                    break

                eventos.agregar_turno(enemy)
                time.sleep(1)

    eventos.limpiar_turnos()


def actualizar_puntaje_nyx():
    """Calcula el puntaje actual de Nyx leyendo el Diccionario de Estado del Mundo."""
    salas_visitadas = len(estado_mundo.filtrar_por_estado("sala", "visitada"))
    misiones_hechas = len(estado_mundo.filtrar_por_estado("mision", "completada"))
    jefes_derrotados = len(estado_mundo.filtrar_por_estado("jefe", "derrotado"))

    puntaje = ranking.calcular_puntaje(
        salas_visitadas, misiones_hechas, jefes_derrotados, Nyx["health"]
    )
    ranking.registrar_puntaje(
        "Nyx", Nyx["ally_god"], puntaje, misiones_hechas, jefes_derrotados
    )
    return puntaje, salas_visitadas, misiones_hechas, jefes_derrotados


def mostrar_final_partida():
    """
    Ejecuta el desenlace de The Ballad of Nyx al llegar al Santuario Oculto,
    registra el puntaje final y muestra el Ranking ordenado con Merge Sort.
    """
    puntaje, salas_vis, misiones_ok, jefes_ok = actualizar_puntaje_nyx()

    print("\n" + "=" * 62)
    print("          FIN DE LA AVENTURA - THE BALLAD OF NYX")
    print("=" * 62)

    if jefes_ok >= 2 and misiones_ok >= 5:
        print("[Final Verdadero - Leyenda Olímpica]")
        print(f"Con el poder de {Nyx['ally_god']}, Nyx cruzó el Santuario Oculto tras")
        print("derrotar a los grandes jefes y restaurar el equilibrio del reino.")
    elif jefes_ok >= 1:
        print("[Final Heroico - Guardiana del Santuario]")
        print(f"Guiada por {Nyx['ally_god']}, Nyx alcanzó el Santuario Oculto y selló")
        print("la oscuridad, dejando su nombre grabado entre los guerreros.")
    else:
        print("[Final de Ascensión - El Despertar]")
        print(f"Nyx descubrió el pasadizo al Santuario Oculto junto a {Nyx['ally_god']}")
        print("y sobrevivió para contar su balada a las próximas generaciones.")

    print(f"\n  Salas exploradas     : {salas_vis}")
    print(f"  Misiones completadas : {misiones_ok}")
    print(f"  Jefes derrotados     : {jefes_ok} / 2")
    print(f"  Puntaje final de Nyx : {puntaje}")
    ranking.mostrar_ranking()
    print("=" * 62)


def menu_ranking():
    """Menú interactivo del Ranking (Merge Sort + Búsqueda Lineal y Binaria)."""
    while True:
        puntaje_nyx, _, _, _ = actualizar_puntaje_nyx()
        print(f"\n=== [RANKING DE GUERREROS] Tu puntaje actual (Nyx): {puntaje_nyx} ===")
        print("1. Ver Ranking ordenado (Merge Sort - O(n log n))")
        print("2. Buscar guerrero por nombre (Búsqueda Lineal - O(n))")
        print("3. Buscar guerrero por puntaje exacto (Búsqueda Binaria - O(log n))")
        print("4. Volver al Menú Principal")

        op_rank = input("Elige una opción (1-4): ").strip()

        if op_rank == "1":
            ranking.mostrar_ranking()
        elif op_rank == "2":
            nombre = input("Nombre del guerrero a buscar (ej. Nyx, Orion): ").strip()
            encontrado = ranking.busqueda_lineal_jugador(ranking.tabla_ranking, nombre)
            if encontrado:
                print(
                    f"[Búsqueda Lineal] Encontrado -> {encontrado['nombre']} | "
                    f"Dios: {encontrado['dios']} | Puntaje: {encontrado['puntaje']} | "
                    f"Misiones: {encontrado['misiones']} | Jefes: {encontrado['jefes']}"
                )
            else:
                print(f"[Búsqueda Lineal] No existe ningún guerrero llamado '{nombre or '(vacío)'}'.")
        elif op_rank == "3":
            entrada = input("Ingresa el puntaje exacto a buscar (ej. 450): ").strip()
            try:
                puntaje_obj = int(entrada)
                if puntaje_obj < 0:
                    print("[Búsqueda Binaria] El puntaje no puede ser negativo.")
                    continue
                ordenado_asc = ranking.merge_sort_ranking(
                    ranking.tabla_ranking, clave="puntaje", descendente=False
                )
                encontrado = ranking.busqueda_binaria_puntaje(ordenado_asc, puntaje_obj)
                if encontrado:
                    print(
                        f"[Búsqueda Binaria] Puntaje {puntaje_obj} pertenece a -> "
                        f"{encontrado['nombre']} (Dios: {encontrado['dios']}, "
                        f"Misiones: {encontrado['misiones']}, Jefes: {encontrado['jefes']})"
                    )
                else:
                    print(f"[Búsqueda Binaria] No hay ningún guerrero con puntaje exacto {puntaje_obj}.")
            except ValueError:
                print("[Búsqueda Binaria] Entrada inválida. Debes ingresar un número entero.")
        elif op_rank == "4":
            break
        else:
            print("[Ranking] Opción inválida. Ingresa un número del 1 al 4.")


def menu_mapa_mundo(mapa_mundo):
    """
    Menú interactivo del Mapa del Mundo (Grafo + BFS + DFS).
    Trabaja conectado con estado_mundo.py (diccionario) e historial.py (pila).
    Retorna True si el jugador activa el final de la partida en el Santuario Oculto.
    """
    ubicacion_actual = estado_mundo.consultar_estado("nyx_ubicacion", "Cueva Ancestral")
    if not mapa_mundo.existe_nodo(ubicacion_actual):
        ubicacion_actual = "Cueva Ancestral"
        estado_mundo.insertar_o_actualizar_estado("nyx_ubicacion", ubicacion_actual)

    while True:
        bloqueadas = estado_mundo.filtrar_por_estado("sala", "bloqueada")
        print(f"\n=== [MAPA DEL MUNDO - GRAFO] Ubicación actual: {ubicacion_actual} ===")
        if bloqueadas:
            print(f"  [!] Salas bloqueadas actualmente: {', '.join(bloqueadas)}")

        print("1. Viajar a una sala conectada")
        print("2. Consultar ruta más corta / alternativa (BFS)")
        print("3. Ver zonas alcanzables y aisladas (DFS)")
        print("4. Bloquear o desbloquear una sala (Probar rutas alternativas)")
        print("5. Mostrar mapa completo (Lista de Adyacencia)")
        print("6. Volver al Menú Principal")

        op_mapa = input("Elige una opción (1-6): ").strip()

        if op_mapa == "1":
            vecinos = mapa_mundo.obtener_vecinos(ubicacion_actual)
            if not vecinos:
                print("[Mapa] No hay caminos conectados desde tu ubicación actual.")
                continue

            print("\nSalas conectadas:")
            for idx, sala in enumerate(vecinos, 1):
                estado_sala = estado_mundo.consultar_estado(("sala", sala), "sin_visitar")
                print(f"  {idx}) {sala} [{estado_sala}]")

            eleccion = input("Elige el número de la sala (o '0' para cancelar): ").strip()
            try:
                idx_sala = int(eleccion) - 1
                if idx_sala == -1:
                    continue
                if 0 <= idx_sala < len(vecinos):
                    destino = vecinos[idx_sala]
                    if destino in bloqueadas:
                        print(f"[Mapa] ¡Paso bloqueado! No puedes entrar a '{destino}'. Usa BFS para buscar una ruta alternativa.")
                    else:
                        estado_previo = estado_mundo.consultar_estado(("sala", destino), "sin_visitar")
                        historial.registrar_accion("moverse", {
                            "sala_origen": ubicacion_actual,
                            "sala_destino": destino,
                            "estado_previo_destino": estado_previo
                        })
                        ubicacion_actual = destino
                        estado_mundo.insertar_o_actualizar_estado("nyx_ubicacion", ubicacion_actual)
                        estado_mundo.insertar_o_actualizar_estado(("sala", ubicacion_actual), "visitada")
                        print(f"[Mapa] Nyx viaja hacia: {ubicacion_actual}.")

                        if ubicacion_actual == "Santuario Oculto":
                            print("\n[Historia] ¡Has llegado al legendario Santuario Oculto!")
                            cerrar = input("¿Deseas reclamar el Santuario y concluir la aventura ahora? (s/n): ").strip().lower()
                            if cerrar == "s":
                                mostrar_final_partida()
                                return True
                else:
                    print("[Mapa] Opción fuera de rango.")
            except ValueError:
                print("[Mapa] Entrada inválida. Debes ingresar un número.")

        elif op_mapa == "2":
            print("\nSalas registradas:", ", ".join(mapa_mundo.obtener_nodos()))
            destino = input("Ingresa el nombre exacto de la sala destino: ").strip()

            if not mapa_mundo.existe_nodo(destino):
                print(f"[BFS] La sala '{destino}' no existe en el mapa.")
            else:
                ruta = mapa_mundo.bfs_ruta_mas_corta(ubicacion_actual, destino, bloqueados=bloqueadas)
                if ruta:
                    print(f"[BFS] Ruta más corta ({len(ruta) - 1} saltos): {' -> '.join(ruta)}")
                else:
                    print(f"[BFS] No existe ninguna ruta posible desde '{ubicacion_actual}' hasta '{destino}' (zona aislada o bloqueada).")

        elif op_mapa == "3":
            alcanzables = mapa_mundo.dfs_zonas_alcanzables(ubicacion_actual, bloqueados=bloqueadas)
            aisladas = mapa_mundo.detectar_zonas_aisladas(ubicacion_actual, bloqueados=bloqueadas)
            print(f"\n[DFS] Zonas alcanzables desde '{ubicacion_actual}' ({len(alcanzables)}):")
            print("  ->", ", ".join(alcanzables) if alcanzables else "Ninguna")
            print(f"[DFS] Zonas aisladas o inaccesibles ({len(aisladas)}):")
            print("  ->", ", ".join(aisladas) if aisladas else "Ninguna")

        elif op_mapa == "4":
            salas = [s for s in mapa_mundo.obtener_nodos() if s != ubicacion_actual]
            for idx, sala in enumerate(salas, 1):
                est = estado_mundo.consultar_estado(("sala", sala), "sin_visitar")
                print(f"  {idx}) {sala} [{est}]")
            eleccion = input("Elige el número de la sala a bloquear/desbloquear (o '0' para cancelar): ").strip()
            try:
                idx_sala = int(eleccion) - 1
                if idx_sala == -1:
                    continue
                if 0 <= idx_sala < len(salas):
                    sala_obj = salas[idx_sala]
                    est_actual = estado_mundo.consultar_estado(("sala", sala_obj), "sin_visitar")
                    nuevo_est = "sin_visitar" if est_actual == "bloqueada" else "bloqueada"
                    estado_mundo.insertar_o_actualizar_estado(("sala", sala_obj), nuevo_est)
                    print(f"[Estado del Mundo] '{sala_obj}' cambió a: {nuevo_est}.")
                else:
                    print("[Mapa] Opción fuera de rango.")
            except ValueError:
                print("[Mapa] Entrada inválida. Debes ingresar un número.")

        elif op_mapa == "5":
            print("\n--- [Mapa del Mundo] Lista de Adyacencia ---")
            mapa_mundo.mostrar_grafo()

        elif op_mapa == "6":
            return False
        else:
            print("[Mapa] Opción inválida. Ingresa un número del 1 al 6.")


def aplicar_recuperacion_aleatoria():
    """Recompensa de progresión: Nyx recupera HP o PM al azar."""
    tipo = random.choice(["health", "mp"])
    cantidad = random.randint(10, 25)

    if tipo == "health":
        Nyx["health"] += cantidad
        print(f"[Recompensa] Nyx recupera {cantidad} de salud. Salud actual: {Nyx['health']}")
    else:
        Nyx["mp"] += cantidad
        print(f"[Recompensa] Nyx recupera {cantidad} PM. PM actuales: {Nyx['mp']}")


def sincronizar_misiones_en_estado(raiz_misiones):
    """Copia el estado de cada misión al diccionario del mundo: ('mision', 'M1') -> 'completada'."""
    for grupo in misiones.recorrido_por_niveles(raiz_misiones):
        for m in grupo:
            estado_mundo.insertar_o_actualizar_estado(("mision", m.id), m.estado())


def desbloquear_santuario(mapa_mundo):
    """Conecta la zona aislada 'Santuario Oculto' al grafo (el Árbol afecta al Grafo)."""
    if "Santuario Oculto" in mapa_mundo.obtener_vecinos("Altar Oscuro"):
        return

    mapa_mundo.agregar_arista("Altar Oscuro", "Santuario Oculto")
    estado_mundo.insertar_o_actualizar_estado(("sala", "Santuario Oculto"), "sin_visitar")
    print("\n[Mapa] ¡Un pasadizo secreto se abre! 'Altar Oscuro' ahora conecta con 'Santuario Oculto'.")

    ruta = mapa_mundo.bfs_ruta_mas_corta("Cueva Ancestral", "Santuario Oculto")
    if ruta:
        print(f"[BFS] Ruta más corta desde el inicio: {' -> '.join(ruta)}")


def completar_mision_en_juego(raiz_misiones, mapa_mundo):
    disponibles = misiones.misiones_disponibles(raiz_misiones)
    if disponibles:
        print("\nMisiones disponibles ahora:")
        for m in disponibles:
            print(f"  {m.id}: {m.nombre} (Sala: {m.sala})")
    else:
        print("\nNo quedan misiones disponibles.")

    entrada = input("Escribe el ID de la misión a completar (ej. M1) o '0' para cancelar: ").strip()
    if entrada in ("", "0"):
        print("[Misiones] Cancelado.")
        return

    nodo = misiones.buscar_mision(raiz_misiones, entrada)
    if (nodo is not None and nodo.estado() == "disponible"
            and nodo.recompensa_item is not None
            and len(Nyx["inventory"]) >= Nyx["Max_capacity"]):
        print("[Misiones] Tu inventario está lleno. Libera espacio (opción 2) para poder recibir la recompensa.")
        return

    exito, nodo = misiones.completar_mision(raiz_misiones, entrada)
    if not exito:
        return

    # 1) Estado del mundo (diccionario)
    estado_mundo.insertar_o_actualizar_estado("ultima_mision_completada", nodo.id)
    sincronizar_misiones_en_estado(raiz_misiones)

    # 2) Recuperación aleatoria de HP o PM
    aplicar_recuperacion_aleatoria()

    # 3) Ítem real al inventario
    if nodo.recompensa_item:
        print(f"[Recompensa] Recibes: {nodo.recompensa_item}")
        inventario.Add_item_to_inventory(Nyx["inventory"], nodo.recompensa_item, Nyx["Max_capacity"])

    # 4) Efecto sobre el grafo (Santuario Oculto)
    if nodo.abre_santuario:
        desbloquear_santuario(mapa_mundo)


def menu_arbol_misiones(raiz_misiones, mapa_mundo):
    while True:
        print("\n=== [ÁRBOL DE MISIONES] ===")
        print("1. Ver árbol de misiones (Preorden)")
        print("2. Ver misiones por etapa (Por Niveles)")
        print("3. Completar una misión")
        print("4. Volver al Menú Principal")

        op_mis = input("Elige una opción (1-4): ").strip()

        if op_mis == "1":
            print("\n--- [Árbol de Misiones] (Preorden) ---")
            misiones.preorden(raiz_misiones)
        elif op_mis == "2":
            misiones.mostrar_por_niveles(raiz_misiones)
        elif op_mis == "3":
            completar_mision_en_juego(raiz_misiones, mapa_mundo)
        elif op_mis == "4":
            break
        else:
            print("[Misiones] Opción inválida. Ingresa un número del 1 al 4.")


# Bloque de ejecución y Menú Principal
if __name__ == "__main__":
    print("Bienvenido a La Balada de Nyx")
    select_ally()

    mapa_mundo = grafo.construir_mapa_nyx()
    estado_mundo.inicializar_mundo(mapa_mundo.obtener_nodos(), "Cueva Ancestral")
    estado_mundo.insertar_o_actualizar_estado("nyx_dios_aliado", Nyx["ally_god"])
    raiz_misiones = misiones.construir_arbol_misiones_nyx()
    sincronizar_misiones_en_estado(raiz_misiones)

    inventario.Add_item_to_inventory(Nyx["inventory"], "herbs", Nyx["Max_capacity"])
    inventario.Add_item_to_inventory(Nyx["inventory"], "herbs", Nyx["Max_capacity"])
    inventario.Add_item_to_inventory(Nyx["inventory"], "ginsing", Nyx["Max_capacity"])
    inventario.Add_item_to_inventory(Nyx["inventory"], "ginsing", Nyx["Max_capacity"])

    while True:
        print("\n--- [Menú] MENÚ PRINCIPAL ---")
        print("1. Sistema de Crafteo")
        print("2. Gestionar Inventario (Usar, Tirar, Ordenar y Buscar)")
        print("3. Entrar en Combate")
        print("4. Deshacer Última Acción")
        print("5. Explorar la Mazmorra")
        print("6. Ver Estado del Mundo")
        print("7. Mapa del Mundo (Grafo, BFS y DFS)")
        print("8. Árbol de Misiones")
        print("9. Ranking de Guerreros (Merge Sort y Búsqueda)")
        print("10. Salir")

        op = input("Elige una opción (1-10): ").strip()

        if op == "1":
            crafting_system()
        elif op == "2":
            menu_inventario()
        elif op == "3":
            Enemy_Set_up()
            combat_phase()
        elif op == "4":
            historial.deshacer_accion(Nyx["inventory"])

        elif op == "5":
            print("\n--- [Sistema] Generando la Mazmorra ---")
            conexiones_mapa = []
            salas_generadas = []
            nombres_disponibles = [
                "Isla Aislada", "Bosque Muerto", "Volcán Extraño", "Cripta Olvidada",
                "Lago Abisal", "Templo en Ruinas", "Altar Oscuro", "Caverna de Cristal",
                "Torreón Perdido", "Cueva Susurrante", "Santuario de Sangre", "Laberinto de Sombras",
                "Salones Resonantes", "Ruinas Hundidas", "Cementerio Maldito", "Aguja de Obsidiana"
            ]

            sala_inicial = "Cueva Ancestral"
            mazmorra.generar_mazmorra_ramificacion_aleatoria(
                sala_inicial, 0, 2, 1, 3, conexiones_mapa, salas_generadas, nombres_disponibles
            )
            # Preservamos jefes derrotados, misiones y salas ya visitadas del Mapa del Mundo
            for s in salas_generadas:
                if estado_mundo.consultar_estado(("sala", s), None) is None:
                    estado_mundo.insertar_o_actualizar_estado(("sala", s), "sin_visitar")
            estado_mundo.insertar_o_actualizar_estado("nyx_ubicacion", sala_inicial)
            estado_mundo.insertar_o_actualizar_estado(("sala", sala_inicial), "visitada")

            print(f"[Mapa] ¡Mazmorra generada! {len(salas_generadas)} salas esperan por ti.")

            eventos.limpiar_turnos()
            eventos_posibles = [
                "[Entorno] Un murciélago gigante roza tu cabeza en la oscuridad.",
                "[Entorno] Escuchas pasos pesados y metálicos resonando a lo lejos.",
                "[Entorno] Una ráfaga de viento helado casi apaga tu antorcha.",
                "[Entorno] Sientes una presencia ancestral observándote."
            ]
            for _ in range(len(salas_generadas)):
                eventos.agregar_turno(random.choice(eventos_posibles))

            sala_actual = sala_inicial
            explorando = True

            while explorando:
                print(f"\n[MAPA] Estás en: {sala_actual}")
                salas_conectadas = [destino for origen, destino in conexiones_mapa if origen == sala_actual]

                if len(salas_conectadas) == 0:
                    print("[Exploración] ¡Esta sala es un callejón sin salida! Encuentras un 'fungi' brillante en el suelo.")
                    inventario.Add_item_to_inventory(Nyx["inventory"], "fungi", Nyx["Max_capacity"])

                print("\n1. Moverse  2. Ver historial  3. Deshacer movimiento  4. Salir de la mazmorra")
                accion_mazmorra = input("Opción: ").strip()

                if accion_mazmorra == "1":
                    if not salas_conectadas:
                        print("[Sistema] No hay salidas desde aquí. ¡Utiliza la opción de deshacer para retroceder!")
                        continue

                    print("[Mapa] Salas conectadas:")
                    for idx, sala in enumerate(salas_conectadas, 1):
                        print(f"{idx}) {sala}")

                    opcion_sala = input("Elige el número de la sala: ").strip()

                    try:
                        idx_sala = int(opcion_sala) - 1
                        if 0 <= idx_sala < len(salas_conectadas):
                            sala_destino = salas_conectadas[idx_sala]

                            estado_previo = estado_mundo.consultar_estado(("sala", sala_destino), "sin_visitar")
                            historial.registrar_accion("moverse", {
                                "sala_origen": sala_actual,
                                "sala_destino": sala_destino,
                                "estado_previo_destino": estado_previo
                            })
                            sala_actual = sala_destino
                            estado_mundo.insertar_o_actualizar_estado("nyx_ubicacion", sala_actual)
                            estado_mundo.insertar_o_actualizar_estado(("sala", sala_actual), "visitada")
                            print(f"\n[Exploración] Te adentras valientemente en: {sala_actual}")

                            evento_actual = eventos.siguiente_turno()
                            if evento_actual:
                                print(f"{evento_actual}")
                            else:
                                print("[Entorno] Todo está extrañamente tranquilo (Cola de eventos vacía).")
                        else:
                            print("[Sistema] Opción fuera de rango. Intentas caminar contra una pared sólida.")
                    except ValueError:
                        print("[Sistema] Opción no válida. Debes ingresar el número de la sala.")

                elif accion_mazmorra == "2":
                    historial.mostrar_historial_completo()

                elif accion_mazmorra == "3":
                    sala_devuelta = historial.deshacer_accion(Nyx["inventory"])
                    if sala_devuelta:
                        sala_actual = sala_devuelta
                        print("[Historia] (El evento que acababas de presenciar se desvanece en el tiempo...)")

                elif accion_mazmorra == "4":
                    print("[Exploración] Escapas de la mazmorra y vuelves al campamento.")
                    explorando = False
                else:
                    print("[Sistema] Opción no válida. Ingresa 1, 2, 3 o 4.")

        elif op == "6":
            estado_mundo.resumir_progreso_mundo()
            sin_visitar = estado_mundo.filtrar_por_estado("sala", "sin_visitar")
            bloqueadas = estado_mundo.filtrar_por_estado("sala", "bloqueada")
            jefes_vivos = estado_mundo.filtrar_por_estado("jefe", "vivo")
            print(f"  Salas aún sin visitar : {sin_visitar if sin_visitar else 'Ninguna'}")
            print(f"  Salas bloqueadas      : {bloqueadas if bloqueadas else 'Ninguna'}")
            print(f"  Jefes aún con vida    : {jefes_vivos if jefes_vivos else 'Ninguno'}")
            misiones_hechas = estado_mundo.filtrar_por_estado("mision", "completada")
            print(f"  Misiones completadas  : {misiones_hechas if misiones_hechas else 'Ninguna'}")

        elif op == "7":
            juego_terminado = menu_mapa_mundo(mapa_mundo)
            if juego_terminado:
                break

        elif op == "8":
            menu_arbol_misiones(raiz_misiones, mapa_mundo)

        elif op == "9":
            menu_ranking()

        elif op == "10":
            print("[Sistema] Saliendo del juego...")
            break
        else:
            print("[Sistema] Opción inválida. Por favor ingresa un número del 1 al 10.")