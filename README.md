# Torre de Hanói — Edición Sakura

Documentación técnica del código fuente en **Python + Ursina Engine** (vista 2D ortográfica). El juego implementa el clásico rompecabezas de las Torres de Hanói con estética nocturna Sakura, 3 dificultades y 15 niveles (de 3 a 8 discos), sistema de estrellas, récords persistentes en `progreso_hanoi.json`, modo contrarreloj, audio recortado y demostración automática (**Auto-Resolver**).

---

## Arquitectura General

El código está dividido en **11 bloques secuenciales**:

1. **Configuración inicial, paleta de colores y sistema de audio**
2. **Variables globales, récords, persistencia JSON y estado de partida**
3. **Componentes gráficos optimizados e íconos nítidos**
4. **Paisaje de fondo, pétalos animados y contenedores de pantallas**
5. **Pantalla 1: Menú principal**
6. **Pantalla 2: Tus estrellas y récords por nivel**
7. **Pantalla 3: Cómo jugar**
8. **Tablero, postes, placas, barras HUD y modal de victoria**
9. **Lógica de juego, contrarreloj, récords, demo y arrastre**
10. **Navegación entre pantallas y control del mouse / teclado**
11. **Bucle principal de animación fluida (`update`)**

---

## Funcionamiento por Bloques y Funciones

### 1. Configuración inicial y paleta de colores
Inicializa la ventana de Ursina, oculta contadores de depuración (`fps_counter`, `entity_counter`, `collider_counter`), fija la cámara ortográfica (`camera.orthographic = True`, `fov = 11.2`), define la paleta RGBA y carga de forma segura texturas y clips de audio.

* `c_rgb(r, g, b, a=255)`: Convierte valores RGBA de `0–255` al rango normalizado `0.0–1.0` de Ursina.
* `_resolver_ruta_recurso(nombres_base, extensiones)`: Busca archivos en la carpeta raíz del script y en subcarpetas comunes (`assets`, `sonidos`, `audio`, `sounds`, `imagenes`, `img`) probando extensiones en orden. Devuelve `(rel_path, abs_path)` o `(None, None)`.
* `_cargar_textura_fondo(nombre_base)`: Carga una imagen (`png`, `jpg`, `jpeg`, `webp`) con `load_texture` si existe en las rutas permitidas.
* `_cargar_audio_seguro(nombres_base, volumen=0.7, loop=False, autoplay=False)`: Crea instancias de `Audio` controlando excepciones para que no rompa el juego si falta algún archivo.
* `_obtener_duracion_total(snd)`: Lee la duración real en segundos del clip de audio (soportando tanto `length()` como atributo numérico en Panda3D/Ursina).
* `_obtener_duracion_recortada(snd, minimo_seg=0.05)`: Calcula cuánto dura la reproducción restando `RECORTE_SEGUNDOS` al total del clip.
* `_obtener_volumen_musica_contexto()`: Ajusta el volumen de música según la vista activa (`victoria_ui`, `mundo_juego_2d` o menú).
* `_programar_bucle_musica_recortada()`: Reproduce la música recortada y programa el siguiente ciclo con `invoke()` usando un token (`_id_bucle_musica`) para evitar bucles duplicados.
* `actualizar_musica_fondo()`: Sincroniza reproducción, volumen y estado de silencio (`silencio_completo`, `musica_silenciada`, `juego_en_pausa`).
* `_reproducir_con_recorte(snd, volumen, recorte_inicio=0.0)`: Reproduce un sonido aplicando un recorte inicial opcional y deteniéndolo antes del final.
* `reproducir_sonido(clave)`: Dispara los efectos del diccionario `SONIDOS` (`"levantar"`, `"colocar"`, `"error"`, `"victoria"`).
* `reproducir_efecto_estrellas(cant_estrellas, es_auto=False)`: Reproduce el sonido `sfx_estrellas` una vez por cada estrella ganada con un pequeño desfase (nunca en Auto-Resolver).

---

### 2. Variables globales, récords y progreso de estrellas
Define las dificultades (`"Fácil"`, `"Medio"`, `"Difícil"`), la cantidad de discos por nivel (`config_discos`), el estado de las 3 torres (`torres = [[], [], []]`), los contadores de partida y el guardado/carga en `progreso_hanoi.json`.

* `guardar_progreso()`: Guarda `estrellas` y `records` en `progreso_hanoi.json` en formato JSON.
* `cargar_progreso()`: Carga y valida `estrellas` y `records` desde `progreso_hanoi.json` al iniciar el programa.
* `formatear_mm_ss(segundos_val)`: Convierte segundos en formato de reloj `"MM:SS"`.
* `obtener_limite_contrarreloj(num_discos)`: Calcula el tiempo límite para el modo contrarreloj en función de los movimientos óptimos: $\max(25.0,\ (2^n - 1) \times 2.2)$.

---

### 3. Componentes gráficos optimizados e íconos nítidos
Construye elementos visuales compuestos a partir de entidades básicas (`quad`, `circle`) y admite texturas individuales como `Estrella_Logro` (con respaldo geométrico o `estrellas_nivel`).

* `crear_capsula(padre, x, y, z, ancho, alto, col)`: Dibuja una barra/píldora con extremos redondeados usando un `quad` y dos `circle`, añadiendo el método `set_color()`.
* `crear_panel_redondeado(padre, x, y, z, ancho, alto, col_fondo, col_borde=None, radio=0.045)`: Crea un panel rectangular con esquinas redondeadas y borde opcional.
* `crear_triangulo_punta(padre, x, y, z, tam=0.036, col=TEXTO_CAFE, rot_z=0)`: Genera un triángulo con 24 franjas finas decrecientes para conservar la punta nítida.
* `crear_estrella_5p(padre, pos=(0, 0, 0), tam=0.032, encendido=True, con_sombra=True)`: Crea una estrella de 5 puntas (usando `Estrella_Logro` si está disponible o el respaldo geométrico con facetas de luz y sombra) y expone `set_encendido()`.
* `crear_grupo_tres_estrellas(padre, pos=(0, 0, 0), escala=(0.42, 0.19, 1.0))`: Arma el conjunto de 3 estrellas en arco con métodos `set_cantidad_estrellas()` y `animar_rebote()`.
* `crear_boton_pildora_menu(...)`: Crea un botón tipo cápsula con sombra inferior, brillo superior, `Button` interactivo y `set_visible_completo()`.
* `crear_logo_play(...)`: Dibuja el triángulo de play.
* `crear_logo_trofeo(...)`: Dibuja un ícono de trofeo.
* `crear_logo_info(...)`: Dibuja un círculo con la letra `"i"`.
* `crear_logo_salir(...)`: Dibuja un ícono de salida con puerta y flecha.
* `crear_logo_reiniciar(...)`: Dibuja una flecha circular abierta de reinicio.
* `crear_icono_chevron(...)`: Dibuja flechas `<` o `>` para cambiar de dificultad.
* `crear_flor_sakura(...)`: Dibuja una flor de sakura de 5 pétalos con centro claro y detalle central.

---

### 4. Paisaje de fondo
Configura el fondo (`fondo_menu` / `fondo_juego` o el respaldo `fondo_vectorial`), los pétalos flotantes (`petalos_sakura`) y los contenedores raíz de cada pantalla (`menu_principal_ui`, `menu_estrellas_ui`, `menu_ayuda_ui`, `juego_ui`, `victoria_ui`, `mundo_juego_2d`).

---

### 5. Pantalla 1: Menú principal
Crea el banner superior con una mini torre decorativa, los botones de acción a la izquierda (**Iniciar Juego**, selector de **Dificultad**, **Mis Estrellas**, **Cómo Jugar**, **Salir**) y el panel derecho de selección rápida de niveles (`1–5`) por dificultad.

* `seleccionar_nivel_circular(d_i, niv)`: Selecciona la dificultad y el nivel al pulsar un botón circular.
* `actualizar_selector_menu()`: Actualiza el texto de dificultad activa y resalta los niveles seleccionados o ya completados con estrellas.
* `cambiar_dificultad(delta)`: Cambia cíclicamente entre `"Fácil"`, `"Medio"` y `"Difícil"`.

---

### 6. Pantalla 2: Tus estrellas y récords por nivel
Muestra el arco superior de 3 estrellas animado, el total acumulado (`0 / 45`) y tres columnas (una por dificultad) con el subtotal (`0 / 15`), las estrellas de cada nivel y el mejor récord (`movimientos · MM:SS`).

* `actualizar_vista_estrellas()`: Recalcula totales y subtotales, enciende las estrellas ganadas por nivel y muestra el mejor registro o `"--"`.

---

### 7. Pantalla 3: Cómo jugar
Muestra un panel con las reglas del juego (arrastrar o hacer clic entre torres, regla de no poner un disco grande sobre uno pequeño, modo contrarreloj, reinicio y objetivo en la Torre C) y el botón para volver al menú.

---

### 8. Tablero, postes, placas, barras HUD y modal de victoria
Construye la base de madera, las tres torres (**Torre A**, **Torre B**, **Torre C**) con postes, anillos dorados y `hologramas_postes`, el `halo_seleccion`, la barra superior del HUD, los botones inferiores y el modal de victoria (`victoria_ui` y `ent_estrellas_victoria`).

* `_refrescar_botones_audio()`: Actualiza el estado visual y el texto de `Música: ON/OFF` y `Audio: ON/MUTE ALL`.
* `alternar_silencio_musica()`: Alterna el silencio de la música de fondo.
* `alternar_silencio_completo()`: Silencia o reactiva música y efectos de sonido, deteniendo los clips activos al activar el mute total.

---

### 9. Lógica de juego, contrarreloj, récords, demo y arrastre
Implementa las reglas de validación, cálculo de estrellas, cronómetro normal y contrarreloj, guardado de récords, resolución automática y construcción de niveles.

* `_actualizar_fondo_segun_modo(es_partida)`: Cambia entre la textura de partida y la de menú si existen.
* `limpiar_tareas_demo()`: Avanza `id_demo_actual` y destruye las entidades programadas de una demo anterior.
* `_refrescar_texto_reloj()`: Refresca el texto del temporizador (y lo pone en rojo si en contrarreloj quedan $\le 10$ segundos).
* `alternar_modo_contrarreloj()`: Activa o desactiva el modo contrarreloj y reconstruye el nivel.
* `calcular_estrellas_actuales()`: Calcula de `1` a `3` estrellas según los movimientos realizados frente al mínimo óptimo $(2^n - 1)$.
* `actualizar_estrellas_hud()`: Actualiza en vivo las 3 estrellas de la barra superior.
* `obtener_mouse_mundo()`: Convierte las coordenadas del mouse a coordenadas del mundo 2D (`mouse.x * camera.fov`, `mouse.y * camera.fov`).
* `calcular_y_disco(indice_en_torre)`: Calcula la coordenada `Y` de un disco según su posición en la torre.
* `crear_onda_choque(x, y, col_disco)`: Genera una onda expansiva al colocar un disco.
* `lanzar_fuegos_artificiales()`: Crea partículas de colores sobre las tres torres al ganar.
* `_ocultar_victoria()`: Oculta el modal de victoria y restaura los botones del juego.
* `mostrar_modal_victoria(cant_estrellas, texto_resumen="", es_auto=False)`: Muestra el modal de victoria, anima las estrellas y reproduce su efecto sonoro.
* `_registrar_record_nivel(dif_nom, niv_idx, movs_hechos, tiempo_empleado)`: Actualiza `mejor_movs` y `mejor_tiempo` si se mejora el registro anterior.
* `_fallo_contrarreloj()`: Finaliza la partida y bloquea los movimientos si el tiempo contrarreloj llega a cero.
* `ejecutar_movimiento_logico(idx_origen, idx_destino, es_demo=False)`: Valida y realiza el movimiento del disco superior, actualiza movimientos/estrellas/efectos y comprueba la victoria.
* `_generar_secuencia_hanoi(n, origen, auxiliar, destino, pasos)`: Algoritmo recursivo clásico que genera la lista de movimientos óptimos de la Torre de Hanói.
* `iniciar_demo_resolucion()`: Reinicia el nivel y ejecuta la secuencia óptima paso a paso con `invoke()`, sin sumar estrellas ni récords.
* `construir_nivel()`: Limpia entidades previas, reinicia variables y crea los discos ordenados en la Torre A.
* `verificar_victoria()`: Comprueba si todos los discos están en la Torre C, asigna estrellas (incluyendo +1 estrella extra en contrarreloj si es menor a 3), guarda récords y abre el modal de victoria.

---

### 10. Navegación entre pantallas y control del mouse / teclado
Gestiona las transiciones entre vistas y el control por arrastre o clic del jugador.

* `mostrar_menu_principal()`: Abre el menú principal y oculta las demás vistas.
* `mostrar_tus_estrellas()`: Abre la vista de estrellas y récords.
* `mostrar_como_jugar()`: Abre la vista de instrucciones.
* `iniciar_partida()`: Activa el tablero y la UI de juego y construye el nivel.
* `avanzar_siguiente_nivel()`: Pasa al siguiente nivel o a la siguiente dificultad al completar el nivel 5.
* `obtener_torre_cercana(mx, radio_max=2.35)`: Devuelve el índice de la torre más cercana en `X` dentro de `radio_max`, o `None`.
* `input(key)`: Maneja `left mouse down` y `left mouse up` para arrastrar el disco superior o seleccionarlo con un clic y soltarlo con otro clic en la torre destino.
* `_actualizar_hologramas(disco_activo, x_ref, torre_origen)`: Posiciona y colorea la vista previa (verde si es válido, rojo si no) sobre la torre cercana.

---

### 11. Bucle principal de animación fluida
Ejecuta en cada fotograma (`update()`):

* Movimiento y rotación continua de los pétalos de sakura (`petalos_sakura`).
* Pulsación suave del logo superior de estrellas (`top_estrellas_logo`) y del `halo_seleccion`.
* Actualización del cronómetro (ascendente en modo normal o descendente en contrarreloj), redibujando el texto solo cuando cambia el segundo.
* Seguimiento del cursor al arrastrar un disco y actualización de `_actualizar_hologramas`.
* Interpolación suave (`lerp`) de cada disco hacia su `target_pos`.
* Expansión y desvanecimiento de `ondas_choque`, y movimiento con gravedad y tiempo de vida de `particulas_efecto`.
