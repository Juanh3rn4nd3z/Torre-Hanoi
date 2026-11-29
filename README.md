# # Torre de Hanói

Documentación técnica del código fuente (`main.py` / script principal en **Python + Ursina Engine**). El proyecto implementa el juego clásico de las Torres de Hanói en una vista 2D ortográfica con temática nocturna Sakura, sistema de estrellas, récords persistentes en JSON, modo contrarreloj, audio recortado y demostración automática.

---

## Arquitectura General

El archivo está dividido en **11 bloques secuenciales**:

1. **Configuración inicial, recursos y sistema de audio**
2. **Variables globales, dificultades, récords y persistencia JSON**
3. **Fábrica de componentes gráficos vectoriales e íconos**
4. **Paisaje de fondo, pétalos animados y contenedores de pantallas**
5. **Pantalla 1: Menú principal**
6. **Pantalla 2: Tus estrellas y récords por nivel**
7. **Pantalla 3: Cómo jugar**
8. **Tablero de juego, torres, HUD y modal de victoria**
9. **Lógica de juego, reglas, contrarreloj y demostración automática**
10. **Navegación entre pantallas e interacción con mouse**
11. **Bucle principal de animación (`update`)**

---

## Desglose por Bloques y Funciones

### Bloque 1: Configuración inicial, recursos y audio
Configura la ventana de Ursina, la cámara ortográfica (`camera.orthographic = True`, `fov = 11.2`), la paleta de colores RGBA y la carga segura de imágenes y sonidos.

* `c_rgb(r, g, b, a=255)`: Convierte valores de color de escala `0–255` al rango normalizado `0.0–1.0` requerido por Ursina.
* `_resolver_ruta_recurso(nombres_base, extensiones)`: Busca archivos en la carpeta raíz del script y en subcarpetas comunes (`assets`, `sonidos`, `audio`, `sounds`, `imagenes`, `img`), probando cada extensión en orden. Devuelve `(ruta_relativa, ruta_absoluta)` o `(None, None)`.
* `_cargar_textura_fondo(nombre_base)`: Carga una textura de imagen (`png`, `jpg`, `jpeg`, `webp`) usando `load_texture` si el archivo existe.
* `_cargar_audio_seguro(nombres_base, volumen=0.7, loop=False, autoplay=False)`: Instancia objetos `Audio` capturando excepciones para que el juego no falle si falta algún archivo de sonido.
* `_obtener_duracion_total(snd)`: Obtiene la duración real en segundos del clip de audio (manejando tanto método `length()` como atributo numérico en Panda3D/Ursina).
* `_obtener_duracion_recortada(snd, minimo_seg=0.05)`: Resta `RECORTE_SEGUNDOS` a la duración total del audio para evitar silencios finales largos.
* `_obtener_volumen_musica_contexto()`: Devuelve el volumen correspondiente según la pantalla activa (menú, partida o modal de victoria).
* `_programar_bucle_musica_recortada()`: Reproduce la música de fondo recortada y programa su reinicio mediante `invoke()` usando un token (`_id_bucle_musica`) para evitar bucles duplicados.
* `actualizar_musica_fondo()`: Activa, detiene o ajusta el volumen de la música según el estado de silencio (`musica_silenciada`, `silencio_completo`, `juego_en_pausa`) y la vista activa.
* `_reproducir_con_recorte(snd, volumen, recorte_inicio=0.0)`: Reproduce un efecto de sonido permitiendo recortar tanto el inicio como el final del clip.
* `reproducir_sonido(clave)`: Dispara efectos del diccionario `SONIDOS` (`"levantar"`, `"colocar"`, `"error"`, `"victoria"`).
* `reproducir_efecto_estrellas(cant_estrellas, es_auto=False)`: Reproduce el sonido `sfx_estrellas` escalonado una vez por cada estrella ganada (hasta 3), omitiéndolo en el modo Auto-Resolver.

---

### Bloque 2: Variables globales, récords y progreso de estrellas
Define la estructura de niveles (`"Fácil"`, `"Medio"`, `"Difícil"`, con 5 niveles cada una y de 3 a 8 discos), las pilas de las torres (`torres = [[], [], []]`) y el almacenamiento local en `progreso_hanoi.json`.

* `guardar_progreso()`: Serializa y guarda en `progreso_hanoi.json` las estrellas obtenidas por nivel (`estrellas_progreso`) y las mejores marcas (`records_por_nivel`).
* `cargar_progreso()`: Lee `progreso_hanoi.json` al iniciar el juego, validando tipos y rangos (`0` a `3` estrellas) para evitar errores por archivos corruptos.
* `formatear_mm_ss(segundos_val)`: Convierte una cantidad de segundos a formato de texto `"MM:SS"`.
* `obtener_limite_contrarreloj(num_discos)`: Calcula el tiempo disponible en modo contrarreloj en función de los movimientos óptimos: $\max(25.0,\ (2^n - 1) \times 2.2)$.

---

### Bloque 3: Componentes gráficos optimizados e íconos
Construye elementos de interfaz redondeados e íconos combinando primitivas (`quad`, `circle`) en lugar de depender de imágenes externas.

* `crear_capsula(padre, x, y, z, ancho, alto, col)`: Dibuja una barra con extremos redondeados uniendo un rectángulo central y dos círculos laterales; incluye el método interno `set_color()`.
* `crear_panel_redondeado(padre, x, y, z, ancho, alto, col_fondo, col_borde=None, radio=0.045)`: Genera tarjetas y contenedores con esquinas redondeadas y borde opcional.
* `crear_triangulo_punta(padre, x, y, z, tam=0.036, col=TEXTO_CAFE, rot_z=0)`: Dibuja un triángulo apilando 24 franjas finas decrecientes para mantener los bordes limpios.
* `crear_estrella_5p(padre, pos=(0, 0, 0), tam=0.032, encendido=True, con_sombra=True)`: Construye una estrella de 5 puntas con facetas iluminadas, sombra y el método `set_encendido(activo)` para alternar entre estado ganado (dorado) y vacío (gris azulado).
* `crear_boton_pildora_menu(...)`: Crea botones en forma de cápsula con sombra, brillo superior, entidad `Button` interactiva y método `set_visible_completo(estado)`.
* `crear_logo_play(...)`: Dibuja el triángulo de reproducción.
* `crear_logo_trofeo(...)`: Dibuja un ícono de copa/trofeo.
* `crear_logo_info(...)`: Dibuja un círculo con la letra `"i"`.
* `crear_logo_salir(...)`: Dibuja una puerta con flecha de salida.
* `crear_logo_reiniciar(...)`: Dibuja una flecha circular abierta de reinicio.
* `crear_icono_chevron(...)`: Dibuja flechas `<` o `>` para el selector de dificultad.
* `crear_flor_sakura(...)`: Dibuja una flor de 5 pétalos rosados con centro claro.

---

### Bloque 4: Paisaje de fondo y contenedores de pantallas
Gestiona el escenario visual y agrupa cada interfaz bajo entidades padre independientes (`menu_principal_ui`, `menu_estrellas_ui`, `menu_ayuda_ui`, `juego_ui`, `victoria_ui`, `mundo_juego_2d`).

* Carga `fondo_menu` o `fondo_juego` si existen; en caso contrario activa `fondo_vectorial` (cielo degradado, luna y lago).
* Inicializa 10 partículas en `petalos_sakura` con velocidades y fases aleatorias para animar la caída de pétalos en la UI.

---

### Bloque 5: Pantalla 1 — Menú principal
Construye el banner superior con una mini torre decorativa, los botones principales a la izquierda (**Iniciar Juego**, **Dificultad**, **Mis Estrellas**, **Cómo Jugar**, **Salir**) y el panel derecho de selección rápida por nivel.

* `seleccionar_nivel_circular(d_i, niv)`: Función asignada a cada botón numerado (`1–5`) que fija la dificultad y el nivel seleccionado.
* `actualizar_selector_menu()`: Sincroniza el texto de dificultad activa y colorea los botones circulares según su estado (seleccionado, completado con estrellas o pendiente).
* `cambiar_dificultad(delta)`: Cicla hacia adelante o atrás entre `"Fácil"`, `"Medio"` y `"Difícil"`.

---

### Bloque 6: Pantalla 2 — Tus estrellas y récords por nivel
Muestra el progreso global (`0 / 45` estrellas) y tres columnas (una por dificultad) con el desglose de estrellas y mejores marcas de cada nivel.

* `actualizar_vista_estrellas()`: Recalcula el total de estrellas, los subtotales por dificultad (`0 / 15`), enciende cada estrella ganada y formatea el récord de cada fila (`movs · MM:SS`).

---

### Bloque 7: Pantalla 3 — Cómo jugar
Panel informativo (`menu_ayuda_ui`) que explica los controles (arrastrar o hacer doble clic entre torres), la regla fundamental (no colocar un disco grande sobre uno pequeño), el modo contrarreloj y el objetivo en la Torre C.

---

### Bloque 8: Tablero, postes, placas, HUD y modal de victoria
Construye la base de madera, las tres torres (**Torre A**, **Torre B**, **Torre C**), los indicadores visuales (`hologramas_postes`, `halo_seleccion`), la barra superior de métricas, los botones inferiores y el modal de nivel completado.

* `_refrescar_botones_audio()`: Actualiza el texto y color de los botones `Música: ON/OFF` y `Audio: ON/MUTE ALL`.
* `alternar_silencio_musica()`: Activa o desactiva únicamente la música de fondo.
* `alternar_silencio_completo()`: Silencia o reactiva tanto la música como todos los efectos de sonido, deteniendo cualquier clip en reproducción.

---

### Bloque 9: Lógica de juego, contrarreloj, récords y demostración
Contiene las reglas del juego, el cálculo de puntuación, la resolución automática y la gestión del ciclo de vida de cada nivel.

* `_actualizar_fondo_segun_modo(es_partida)`: Alterna la textura de fondo entre `tex_juego` y `tex_menu`.
* `limpiar_tareas_demo()`: Incrementa `id_demo_actual` y destruye entidades temporizadoras pendientes de una demostración automática.
* `_refrescar_texto_reloj()`: Actualiza el texto del temporizador mostrando tiempo transcurrido o cuenta regresiva (en rojo cuando quedan $\le 10$ segundos).
* `alternar_modo_contrarreloj()`: Activa o desactiva el modo contrarreloj desde el HUD y reconstruye el nivel.
* `calcular_estrellas_actuales()`: Calcula de `1` a `3` estrellas comparando los movimientos realizados contra el mínimo óptimo ($2^n - 1$).
* `actualizar_estrellas_hud()`: Enciende o apaga en tiempo real las 3 estrellas de la barra superior según los movimientos actuales.
* `obtener_mouse_mundo()`: Convierte las coordenadas normalizadas del cursor (`mouse.x`, `mouse.y`) a coordenadas del mundo 2D multiplicando por `camera.fov`.
* `calcular_y_disco(indice_en_torre)`: Calcula la posición vertical (`Y`) correspondiente a una altura dentro de la pila de una torre.
* `crear_onda_choque(x, y, col_disco)`: Crea un anillo expansivo en el punto donde aterriza un disco.
* `lanzar_fuegos_artificiales()`: Genera partículas de colores sobre las tres torres al completar un nivel.
* `_ocultar_victoria()`: Oculta el modal de victoria y restaura los botones del HUD.
* `mostrar_modal_victoria(cant_estrellas, texto_resumen="", es_auto=False)`: Muestra la pantalla de nivel completado, anima la escala de las estrellas con rebote (`curve.out_back`) y dispara su efecto sonoro.
* `_registrar_record_nivel(dif_nom, niv_idx, movs_hechos, tiempo_empleado)`: Compara y actualiza `mejor_movs` y `mejor_tiempo` en `records_por_nivel`, devolviendo `True` si se batió alguna marca.
* `_fallo_contrarreloj()`: Detiene la partida, bloquea controles y muestra aviso cuando el tiempo llega a `00:00`.
* `ejecutar_movimiento_logico(idx_origen, idx_destino, es_demo=False)`: Valida que el movimiento cumpla las reglas de Hanói, actualiza `torres`, mueve el disco a su `target_pos`, incrementa `movimientos` y llama a `verificar_victoria()`.
* `_generar_secuencia_hanoi(n, origen, auxiliar, destino, pasos)`: Algoritmo recursivo clásico que llena la lista `pasos` con la secuencia óptima de $2^n - 1$ movimientos.
* `iniciar_demo_resolucion()`: Reinicia el nivel y ejecuta automáticamente los pasos de `_generar_secuencia_hanoi` mediante llamadas programadas con `invoke()`.
* `construir_nivel()`: Limpia discos y efectos anteriores, reinicia contadores y genera los `NUM_DISCOS` apilados de mayor a menor en la Torre A.
* `verificar_victoria()`: Comprueba si `len(torres[2]) == NUM_DISCOS`, calcula estrellas (otorgando +1 estrella extra si se ganó en contrarreloj, hasta 3), guarda récords en JSON y abre el modal de victoria.

---

### Bloque 10: Navegación entre pantallas e interacción con el mouse
Controla la transición entre interfaces y los dos métodos de control del jugador (arrastrar o hacer clic).

* `mostrar_menu_principal()`: Activa el menú principal y oculta las demás pantallas.
* `mostrar_tus_estrellas()`: Activa la pantalla de estrellas y récords.
* `mostrar_como_jugar()`: Activa la pantalla de instrucciones.
* `iniciar_partida()`: Muestra el tablero 2D, el HUD y construye el nivel actual.
* `avanzar_siguiente_nivel()`: Avanza al siguiente nivel o pasa a la siguiente dificultad tras completar el nivel 5.
* `obtener_torre_cercana(mx, radio_max=2.35)`: Devuelve el índice (`0`, `1` o `2`) de la torre más cercana a la coordenada horizontal `mx`.
* `input(key)`: Callback nativo de Ursina que detecta `left mouse down` y `left mouse up` para gestionar:
  * **Arrastre continuo:** Levantar el disco superior y soltarlo sobre una torre.
  * **Selección por clic:** Un clic levanta el disco superior (mostrando `halo_seleccion`) y un segundo clic sobre otra torre lo deposita.
* `_actualizar_hologramas(disco_activo, x_ref, torre_origen)`: Posiciona una vista previa semitransparente en la torre bajo el cursor (verde si el movimiento es válido, roja si es inválido).

---

### Bloque 11: Bucle principal de animación (`update`)
Función ejecutada automáticamente por Ursina en cada fotograma (`frame`):

* `update()`:
  * Anima la caída y oscilación de `petalos_sakura`.
  * Pulsa la estrella principal en la pantalla de estrellas y `halo_seleccion` durante la partida.
  * Actualiza el cronómetro (ascendente en modo normal, descendente en contrarreloj).
  * Mueve el disco arrastrado junto al cursor y actualiza las guías visuales (`_actualizar_hologramas`).
  * Interpola suavemente (`lerp`) la posición de todos los discos hacia su `target_pos`.
  * Expande y desvanece las ondas de choque (`ondas_choque`) y aplica gravedad a las partículas de fuegos artificiales (`particulas_efecto`).
