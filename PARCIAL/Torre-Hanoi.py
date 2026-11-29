from ursina import *
import random
import math
import json
import os

# =====================================================================
# 1. CONFIGURACIÓN INICIAL Y PALETA DE COLORES
# =====================================================================

# Instancia principal de Ursina y configuración básica de la ventana
app = Ursina()

window.title = "Torre de Hanoi"
window.borderless = False
window.fps_counter.enabled = False
window.entity_counter.enabled = False
window.collider_counter.enabled = False
window.exit_button.visible = False

# Ruta del JSON de progreso/récords y directorio base del script
ARCHIVO_PROGRESO = "progreso_hanoi.json"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def c_rgb(r, g, b, a=255):
    # Convierte valores RGBA de 0-255 a rango normalizado 0.0-1.0 para Ursina
    return color.rgba(r / 255.0, g / 255.0, b / 255.0, a / 255.0)


def _resolver_ruta_recurso(nombres_base, extensiones):
    # Busca archivos en la raíz y en carpetas típicas probando extensiones en orden
    carpetas = ["", "assets", "sonidos", "audio", "sounds", "imagenes", "img"]
    for nombre in nombres_base:
        for carpeta in carpetas:
            for ext in extensiones:
                rel_path = os.path.join(carpeta, nombre + ext) if carpeta else (nombre + ext)
                abs_path = os.path.join(BASE_DIR, rel_path)
                if os.path.exists(abs_path):
                    return rel_path, abs_path
    return None, None


def _cargar_textura_fondo(nombre_base):
    # Carga una textura de imagen si existe en las rutas permitidas
    rel_path, abs_path = _resolver_ruta_recurso([nombre_base], (".png", ".jpg", ".jpeg", ".webp"))
    if rel_path:
        tex = load_texture(rel_path) or load_texture(abs_path)
        if tex is not None:
            return tex
    return None


def _cargar_audio_seguro(nombres_base, volumen=0.7, loop=False, autoplay=False):
    # Carga clips de audio de forma segura para que no rompa el juego si falta un archivo
    if isinstance(nombres_base, str):
        nombres_base = [nombres_base]
    rel_path, abs_path = _resolver_ruta_recurso(nombres_base, (".mp3", ".wav", ".ogg"))
    if not rel_path:
        return None
    for ruta in (rel_path, abs_path):
        try:
            snd = Audio(ruta, autoplay=autoplay, loop=loop, volume=volumen)
            if snd is not None and snd.clip is not None:
                snd.loop = loop
                snd.volume = volumen
                return snd
        except Exception:
            continue
    return None


# Cámara ortográfica fija para trabajar en plano 2D
camera.orthographic = True
camera.fov = 11.2
camera.position = (0, 0, -20)
camera.rotation = (0, 0, 0)
camera.ui.enabled = True

# --- PALETA NOCTURNA SAKURA Y DORADO ---
CIELO_ALTO       = c_rgb(28, 42, 92)
CIELO_MED_ALTO   = c_rgb(52, 70, 128)
CIELO_MEDIO      = c_rgb(86, 102, 162)
CIELO_HORIZONTE  = c_rgb(154, 134, 178)
SOL_BRILLO_EXT   = c_rgb(220, 232, 255, 55)
SOL_BRILLO       = c_rgb(235, 242, 255, 135)
LUNA_CENTRO      = c_rgb(245, 248, 255, 235)

LAGO_SUPERIOR    = c_rgb(36, 56, 108)
LAGO_PROFUNDO    = c_rgb(20, 34, 76)

SAKURA_ROSA      = c_rgb(255, 168, 202)
SAKURA_CLARO     = c_rgb(255, 222, 238)
SAKURA_CENTRO    = c_rgb(235, 95, 145)

BANNER_AZUL      = c_rgb(20, 29, 58, 248)
BANNER_BORDE_ORO = c_rgb(224, 178, 66, 255)
PANEL_OSCURO     = c_rgb(18, 25, 48, 248)
PANEL_INTERNO    = c_rgb(28, 38, 70, 255)
SOMBRA_UI        = c_rgb(8, 12, 26, 210)

BTN_AMARILLO     = c_rgb(248, 176, 36)
BTN_AMARILLO_S   = c_rgb(186, 114, 12)
TEXTO_CAFE       = c_rgb(66, 34, 8)

BTN_MORADO       = c_rgb(122, 44, 186)
BTN_MORADO_S     = c_rgb(72, 20, 122)

BTN_VERDE        = c_rgb(106, 198, 56)
BTN_VERDE_S      = c_rgb(56, 132, 24)
TEXTO_VERDE_OSC  = c_rgb(22, 54, 16)

BTN_AZUL         = c_rgb(44, 132, 224)
BTN_AZUL_S       = c_rgb(24, 78, 152)
TEXTO_AZUL_OSC   = c_rgb(14, 34, 68)

BTN_ROJO         = c_rgb(224, 64, 54)
BTN_ROJO_S       = c_rgb(152, 28, 24)
TEXTO_ROJO_OSC   = c_rgb(64, 12, 12)

CINTA_ROJA       = c_rgb(198, 28, 34)
CINTA_ROJA_S     = c_rgb(128, 14, 18)

HDR_FACIL        = c_rgb(68, 168, 92)
HDR_MEDIO        = c_rgb(58, 124, 198)
HDR_DIFICIL      = c_rgb(124, 68, 184)

ORO_BRILLO        = c_rgb(255, 248, 168)
ORO_VIVO          = c_rgb(255, 206, 36)
ORO_FACETA_CLARA  = c_rgb(255, 228, 96)
ORO_FACETA_OSC    = c_rgb(218, 148, 18)
ORO_BORDE_ESTRELLA= c_rgb(156, 86, 8)
ORO_SOMBRA        = c_rgb(120, 62, 6)
CINTA_ORO         = c_rgb(244, 186, 58)
CINTA_PLIEGUE     = c_rgb(208, 132, 28)
ESTRELLA_VACIA    = c_rgb(68, 80, 120)
ESTRELLA_VACIA_B  = c_rgb(42, 50, 78)
ESTRELLA_VACIA_N  = c_rgb(92, 106, 154)

MADERA_CLARA      = c_rgb(218, 144, 74)
MADERA_OSCURA     = c_rgb(142, 82, 34)
MADERA_LUZ        = c_rgb(242, 184, 116)
MADERA_SOMBRA     = c_rgb(104, 56, 22)
MADERA_GRABADO    = c_rgb(168, 104, 46)
PLACA_TORRE_FONDO = c_rgb(44, 28, 20)
ORO_TOPE_POSTE    = c_rgb(232, 204, 104)
ORO_PLACA         = c_rgb(232, 184, 52)
ORO_PLACA_S       = c_rgb(176, 118, 18)

COLORES_DISCOS = [
    c_rgb(235, 56, 56),
    c_rgb(252, 206, 36),
    c_rgb(38, 142, 238),
    c_rgb(76, 204, 108),
    c_rgb(245, 124, 42),
    c_rgb(168, 92, 235),
    c_rgb(238, 108, 178),
    c_rgb(64, 210, 210)
]

COLORES_BORDE_DISCOS = [
    c_rgb(152, 26, 30),
    c_rgb(178, 124, 14),
    c_rgb(20, 82, 158),
    c_rgb(38, 136, 66),
    c_rgb(168, 72, 18),
    c_rgb(108, 46, 166),
    c_rgb(162, 54, 114),
    c_rgb(28, 136, 138)
]

window.color = CIELO_ALTO

# Textura compuesta de las 3 estrellas para el modal de victoria
tex_estrellas_nivel = _cargar_textura_fondo("estrellas_nivel")

# =====================================================================
# EFECTOS DE SONIDO Y MÚSICA DE FONDO (VOLUMEN ALTO + RECORTE)
# =====================================================================

# Volúmenes altos de música de fondo según pantalla para que se escuche con claridad
VOLUMEN_MUSICA_MENU = 1.0
VOLUMEN_MUSICA_JUEGO = 0.95
VOLUMEN_MUSICA_VICTORIA = 0.85
RECORTE_SEGUNDOS = 1.0
RECORTE_INICIO_ESTRELLAS = 1.0

musica_fondo = _cargar_audio_seguro(
    ["Sonido_Fondo2", "Sonido_Fondo", "sonido_fondo2", "sonido_fondo"],
    volumen=VOLUMEN_MUSICA_MENU,
    loop=True,
    autoplay=False
)
sfx_estrellas = _cargar_audio_seguro(
    ["Etrellas", "Estrellas", "etrellas", "estrellas"],
    volumen=0.95,
    loop=False,
    autoplay=False
)

SONIDOS = {
    "levantar": _cargar_audio_seguro(["levantar"], 0.65),
    "colocar":  _cargar_audio_seguro(["colocar"], 0.75),
    "error":    _cargar_audio_seguro(["error"], 0.70),
    "victoria": _cargar_audio_seguro(["victoria"], 0.90),
}

# Estados de silencio y tokens para cancelar timers pendientes al cambiar de estado
musica_silenciada = False
silencio_completo = False
juego_en_pausa = False
_id_secuencia_estrellas = 0
_id_bucle_musica = 0
_id_corte_sfx = 0


def _obtener_duracion_total(snd):
    # Lee la duración real del clip (length es método en Panda3D/Ursina)
    if snd is None or snd.clip is None:
        return 0.0
    for fuente in (snd.clip, snd):
        attr_len = getattr(fuente, "length", None)
        if callable(attr_len):
            try:
                val = attr_len()
                if isinstance(val, (int, float)) and val > 0:
                    return float(val)
            except Exception:
                pass
        elif isinstance(attr_len, (int, float)) and attr_len > 0:
            return float(attr_len)
    return 0.0


def _obtener_duracion_recortada(snd, minimo_seg=0.05):
    # Calcula cuánto debe sonar un clip restando el recorte configurado
    dur_total = _obtener_duracion_total(snd)
    if dur_total <= 0.0:
        return minimo_seg
    if dur_total > RECORTE_SEGUNDOS + minimo_seg:
        return dur_total - RECORTE_SEGUNDOS
    return max(minimo_seg, dur_total * 0.65)


def _obtener_volumen_musica_contexto():
    # Ajusta el volumen de fondo según la vista activa
    if victoria_ui.enabled:
        return VOLUMEN_MUSICA_VICTORIA
    if mundo_juego_2d.enabled:
        return VOLUMEN_MUSICA_JUEGO
    return VOLUMEN_MUSICA_MENU


def _programar_bucle_musica_recortada():
    # Reproduce la música recortada y programa el siguiente ciclo sin duplicar reproducciones
    global _id_bucle_musica
    _id_bucle_musica += 1
    token_bucle = _id_bucle_musica

    if musica_fondo is None or musica_fondo.clip is None:
        return
    if silencio_completo or musica_silenciada or juego_en_pausa:
        return

    dur_recortada = _obtener_duracion_recortada(musica_fondo, minimo_seg=0.5)
    musica_fondo.loop = False
    musica_fondo.volume = _obtener_volumen_musica_contexto()
    musica_fondo.stop()
    musica_fondo.play()

    def _reiniciar_ciclo(tok=token_bucle):
        if tok != _id_bucle_musica:
            return
        if silencio_completo or musica_silenciada or juego_en_pausa:
            return
        _programar_bucle_musica_recortada()

    invoke(_reiniciar_ciclo, delay=dur_recortada)


def actualizar_musica_fondo():
    # Sincroniza reproducción, volumen y estado de mute de la música de fondo
    global _id_bucle_musica
    if musica_fondo is None:
        return

    debe_silenciar_musica = silencio_completo or musica_silenciada or juego_en_pausa
    if debe_silenciar_musica:
        _id_bucle_musica += 1
        musica_fondo.volume = 0.0
        musica_fondo.stop()
        return

    musica_fondo.volume = _obtener_volumen_musica_contexto()
    if not musica_fondo.playing:
        _programar_bucle_musica_recortada()


def _reproducir_con_recorte(snd, volumen, recorte_inicio=0.0):
    # Reproduce un efecto aplicando recorte inicial (si aplica) y deteniéndolo antes del final
    global _id_corte_sfx
    if snd is None or snd.clip is None:
        return
    _id_corte_sfx += 1
    token_corte = _id_corte_sfx
    dur_total = _obtener_duracion_total(snd)
    inicio_seg = min(max(0.0, recorte_inicio), max(0.0, dur_total - 0.04)) if dur_total > 0 else 0.0
    dur_rec = max(0.04, _obtener_duracion_recortada(snd, minimo_seg=0.04) - inicio_seg)

    snd.loop = False
    snd.volume = volumen
    snd.stop()
    if inicio_seg > 0.0:
        try:
            snd.time = inicio_seg
        except Exception:
            pass
    snd.play()

    def _detener_recorte(tok=token_corte, audio_ref=snd):
        if tok != _id_corte_sfx:
            return
        if audio_ref is not None:
            audio_ref.stop()

    invoke(_detener_recorte, delay=dur_rec)


def reproducir_sonido(clave):
    # Dispara efectos de juego (levantar, colocar, error, victoria)
    if silencio_completo or juego_en_pausa:
        return
    actualizar_musica_fondo()
    snd = SONIDOS.get(clave)
    if snd is not None:
        _reproducir_con_recorte(snd, float(snd.volume or 0.75), recorte_inicio=0.0)


def reproducir_efecto_estrellas(cant_estrellas, es_auto=False):
    # Reproduce el sonido de estrellas una vez por estrella ganada (nunca en Auto-Resolver)
    global _id_secuencia_estrellas
    _id_secuencia_estrellas += 1
    token_act = _id_secuencia_estrellas

    if es_auto or cant_estrellas <= 0 or silencio_completo or juego_en_pausa or sfx_estrellas is None:
        return

    delay_base = 0.14
    paso_desfase = 0.12
    for idx_e in range(min(cant_estrellas, 3)):
        retraso = delay_base + idx_e * paso_desfase

        def _sonar_estrella(tok=token_act):
            if tok != _id_secuencia_estrellas or silencio_completo or juego_en_pausa:
                return
            _reproducir_con_recorte(sfx_estrellas, 0.95, recorte_inicio=RECORTE_INICIO_ESTRELLAS)

        invoke(_sonar_estrella, delay=retraso)


# =====================================================================
# 2. VARIABLES GLOBALES, RÉCORDS Y PROGRESO DE ESTRELLAS
# =====================================================================

# Dificultades, cantidad de niveles por dificultad y discos asignados a cada nivel
dificultades = ["Fácil", "Medio", "Difícil"]
colores_hdr_dif = [HDR_FACIL, HDR_MEDIO, HDR_DIFICIL]
cantidad_niveles_dif = {"Fácil": 5, "Medio": 5, "Difícil": 5}

indice_dificultad = 0
nivel_actual = 1
modo_contrarreloj = False

config_discos = {
    "Fácil":   [3, 4, 5, 5, 6],
    "Medio":   [4, 5, 5, 6, 6],
    "Difícil": [5, 6, 7, 7, 8]
}

MAX_ESTRELLAS_NIVEL = 3
MAX_ESTRELLAS_DIF   = 15
MAX_ESTRELLAS_TOTAL = 45

estrellas_progreso = {
    "Fácil":   [0, 0, 0, 0, 0],
    "Medio":   [0, 0, 0, 0, 0],
    "Difícil": [0, 0, 0, 0, 0]
}

records_por_nivel = {
    nom_dif: [{"mejor_movs": None, "mejor_tiempo": None} for _ in range(5)]
    for nom_dif in dificultades
}


def guardar_progreso():
    # Guarda estrellas y mejores marcas por nivel en JSON
    try:
        payload = {
            "estrellas": estrellas_progreso,
            "records": records_por_nivel
        }
        with open(ARCHIVO_PROGRESO, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
    except OSError:
        pass


def cargar_progreso():
    # Carga progreso previo desde JSON validando tipos y rangos
    if not os.path.exists(ARCHIVO_PROGRESO):
        return
    try:
        with open(ARCHIVO_PROGRESO, "r", encoding="utf-8") as f:
            datos = json.load(f)
        if not isinstance(datos, dict):
            return

        fuente_estrellas = datos.get("estrellas", datos)
        for nom_dif in dificultades:
            lista = fuente_estrellas.get(nom_dif)
            if isinstance(lista, list) and len(lista) == 5:
                estrellas_progreso[nom_dif] = [
                    max(0, min(MAX_ESTRELLAS_NIVEL, int(v))) for v in lista
                ]

        fuente_records = datos.get("records", {})
        for nom_dif in dificultades:
            lista_r = fuente_records.get(nom_dif)
            if isinstance(lista_r, list) and len(lista_r) == 5:
                for i in range(5):
                    item = lista_r[i] if isinstance(lista_r[i], dict) else {}
                    mm = item.get("mejor_movs")
                    mt = item.get("mejor_tiempo")
                    records_por_nivel[nom_dif][i] = {
                        "mejor_movs": int(mm) if isinstance(mm, (int, float)) and mm > 0 else None,
                        "mejor_tiempo": float(mt) if isinstance(mt, (int, float)) and mt >= 0 else None,
                    }
    except (OSError, ValueError, TypeError):
        pass


def formatear_mm_ss(segundos_val):
    # Formatea segundos a MM:SS
    total_seg = max(0, int(round(segundos_val)))
    return f"{total_seg // 60:02d}:{total_seg % 60:02d}"


def obtener_limite_contrarreloj(num_discos):
    # Calcula un tiempo límite base según la cantidad de discos del nivel
    mov_optimos = (2 ** num_discos) - 1
    return max(25.0, mov_optimos * 2.2)


# Geometría de las tres torres en el mundo 2D
NUM_DISCOS = 3
posiciones_x = [-4.3, 0.0, 4.3]
BASE_DISCOS_Y = -1.25
ALTO_DISCO = 0.46

# Estado de torres, discos, efectos y variables de partida
torres = [[], [], []]
todos_discos = []
anillos_base = []
hologramas_postes = []
tareas_demo = []
id_demo_actual = 0

disco_arrastrado = None
torre_origen_arrastre = None
disco_seleccionado_clic = None
torre_origen_clic = None
mouse_down_pos = (0.0, 0.0)
hubo_arrastre = False
offset_x = 0.0
offset_y = 0.0

petalos_sakura = []
particulas_efecto = []
ondas_choque = []
estrellas_hud_vivo = []

movimientos = 0
tiempo = 0.0
tiempo_restante = 0.0
cronometro_activo = False
juego_terminado = False
modo_auto_activo = False


# =====================================================================
# 3. COMPONENTES GRÁFICOS OPTIMIZADOS E ÍCONOS NÍTIDOS
# =====================================================================

def crear_capsula(padre, x, y, z, ancho, alto, col):
    # Dibuja una píldora/barra con extremos redondeados usando un quad y dos círculos
    raiz = Entity(parent=padre, position=(x, y, z))
    w_rect = max(0.002, ancho - alto)
    q = Entity(parent=raiz, model='quad', scale=(w_rect, alto), color=col)
    c1 = Entity(parent=raiz, model='circle', position=(-w_rect / 2, 0, 0), scale=(alto, alto), color=col)
    c2 = Entity(parent=raiz, model='circle', position=(w_rect / 2, 0, 0), scale=(alto, alto), color=col)
    raiz.partes = [q, c1, c2]

    def set_col(nuevo_c):
        for p in raiz.partes:
            p.color = nuevo_c

    raiz.set_color = set_col
    return raiz


def crear_panel_redondeado(padre, x, y, z, ancho, alto, col_fondo, col_borde=None, radio=0.045):
    # Construye un panel rectangular con esquinas redondeadas y borde opcional en una pasada
    raiz = Entity(parent=padre, position=(x, y, z))

    if col_borde:
        bw = ancho + 0.012
        bh = alto + 0.012
        brad = radio + 0.006
        b_w = max(0.01, bw - brad * 2)
        b_h = max(0.01, bh - brad * 2)
        Entity(parent=raiz, model='quad', position=(0, 0, 0.015), scale=(b_w + brad * 2, b_h), color=col_borde)
        Entity(parent=raiz, model='quad', position=(0, 0, 0.015), scale=(b_w, b_h + brad * 2), color=col_borde)
        for dx in (-b_w / 2, b_w / 2):
            for dy in (-b_h / 2, b_h / 2):
                Entity(parent=raiz, model='circle', position=(dx, dy, 0.015), scale=(brad * 2, brad * 2), color=col_borde)

    w_in = max(0.01, ancho - radio * 2)
    h_in = max(0.01, alto - radio * 2)

    Entity(parent=raiz, model='quad', scale=(w_in + radio * 2, h_in), color=col_fondo)
    Entity(parent=raiz, model='quad', scale=(w_in, h_in + radio * 2), color=col_fondo)

    for dx in (-w_in / 2, w_in / 2):
        for dy in (-h_in / 2, h_in / 2):
            Entity(parent=raiz, model='circle', position=(dx, dy, 0), scale=(radio * 2, radio * 2), color=col_fondo)
    return raiz


def crear_triangulo_punta(padre, x, y, z, tam=0.036, col=TEXTO_CAFE, rot_z=0):
    # Genera un triángulo con 24 franjas finas para mantener la punta nítida sin escalones marcados
    raiz = Entity(parent=padre, position=(x, y, z), rotation_z=rot_z)
    pasos = 24
    largo_total = tam * 0.78
    alto_base = tam * 0.92
    paso_x = largo_total / float(pasos)

    for i in range(pasos):
        t = (i + 0.5) / float(pasos)
        px = -largo_total * 0.45 + i * paso_x
        frac_y = max(0.015, 1.0 - t * 0.96)
        alto_franja = alto_base * frac_y
        Entity(
            parent=raiz,
            model='quad',
            position=(px, 0, -i * 0.0001),
            scale=(paso_x * 1.18, alto_franja),
            color=col
        )
    return raiz


def crear_estrella_5p(padre, pos=(0, 0, 0), tam=0.032, encendido=True, con_sombra=True):
    # Estrella de 5 puntas unida al centro con facetas de luz/sombra para HUD y tabla de estrellas
    raiz = Entity(parent=padre, position=pos)

    c_cuerpo = ORO_VIVO if encendido else ESTRELLA_VACIA
    c_claro  = ORO_FACETA_CLARA if encendido else ESTRELLA_VACIA_N
    c_osc    = ORO_FACETA_OSC if encendido else ESTRELLA_VACIA
    c_borde  = ORO_BORDE_ESTRELLA if encendido else ESTRELLA_VACIA_B

    partes_cuerpo = []
    partes_claro  = []
    partes_osc    = []
    partes_borde  = []

    if con_sombra:
        sombra = Entity(
            parent=raiz, model='circle',
            position=(0, -tam * 0.04, 0.008),
            scale=(tam * 0.72, tam * 0.72),
            color=ORO_SOMBRA if encendido else SOMBRA_UI
        )
        partes_borde.append(sombra)

    borde_centro = Entity(
        parent=raiz, model='circle',
        position=(0, 0, 0.003),
        scale=(tam * 0.48, tam * 0.48),
        color=c_borde
    )
    partes_borde.append(borde_centro)

    centro = Entity(
        parent=raiz, model='circle',
        position=(0, 0, -0.002),
        scale=(tam * 0.40, tam * 0.40),
        color=c_cuerpo
    )
    partes_cuerpo.append(centro)

    tramos_borde = [
        (0.12, 0.40, 0.16),
        (0.25, 0.30, 0.16),
        (0.38, 0.19, 0.15),
        (0.49, 0.09, 0.12),
    ]
    tramos_cuerpo = [
        (0.11, 0.33, 0.15),
        (0.24, 0.24, 0.15),
        (0.37, 0.14, 0.14),
        (0.48, 0.05, 0.11),
    ]

    for p_idx in range(5):
        ang_deg = 90 + p_idx * 72
        ang_rad = math.radians(ang_deg)
        cos_a = math.cos(ang_rad)
        sin_a = math.sin(ang_rad)

        for s_idx, (frac_d, ancho_f, largo_f) in enumerate(tramos_borde):
            eb = Entity(
                parent=raiz, model='quad',
                position=(cos_a * tam * frac_d, sin_a * tam * frac_d, 0.002 - s_idx * 0.0004),
                scale=(tam * largo_f, tam * ancho_f),
                rotation_z=ang_deg,
                color=c_borde
            )
            partes_borde.append(eb)

        for s_idx, (frac_d, ancho_f, largo_f) in enumerate(tramos_cuerpo):
            ec = Entity(
                parent=raiz, model='quad',
                position=(cos_a * tam * frac_d, sin_a * tam * frac_d, -0.003 - s_idx * 0.0004),
                scale=(tam * largo_f, tam * ancho_f),
                rotation_z=ang_deg,
                color=c_cuerpo
            )
            partes_cuerpo.append(ec)

        ef = Entity(
            parent=raiz, model='quad',
            position=(
                cos_a * tam * 0.27 - sin_a * tam * 0.025,
                sin_a * tam * 0.27 + cos_a * tam * 0.025,
                -0.007
            ),
            scale=(tam * 0.22, tam * 0.065),
            rotation_z=ang_deg + 6,
            color=c_claro
        )
        partes_claro.append(ef)

    fac_osc = Entity(
        parent=raiz, model='circle',
        position=(tam * 0.04, -tam * 0.04, -0.005),
        scale=(tam * 0.20, tam * 0.20),
        color=c_osc
    )
    partes_osc.append(fac_osc)

    brillo_c = Entity(
        parent=raiz, model='circle',
        position=(-tam * 0.02, tam * 0.03, -0.009),
        scale=(tam * 0.16, tam * 0.15),
        color=ORO_BRILLO if encendido else ESTRELLA_VACIA_N
    )
    partes_claro.append(brillo_c)

    def set_estado(activo):
        nc = ORO_VIVO if activo else ESTRELLA_VACIA
        ncl = ORO_FACETA_CLARA if activo else ESTRELLA_VACIA_N
        nos = ORO_FACETA_OSC if activo else ESTRELLA_VACIA
        nb = ORO_BORDE_ESTRELLA if activo else ESTRELLA_VACIA_B
        for e in partes_cuerpo:
            e.color = nc
        for e in partes_claro:
            e.color = ncl
        for e in partes_osc:
            e.color = nos
        for e in partes_borde:
            e.color = nb

    raiz.set_encendido = set_estado
    return raiz


def crear_boton_pildora_menu(padre, texto, pos, escala, col_prin, col_som, col_txt, escala_txt=1.22, offset_txt_x=0.03, accion=None):
    # Crea un botón tipo cápsula con sombra inferior y brillo superior
    x, y, z = pos
    w, h = escala

    sombra_ent = crear_capsula(padre, x, y - 0.009, z + 0.02, w, h, col_som)
    cuerpo = crear_capsula(padre, x, y, z + 0.01, w, h, col_prin)
    brillo_ent = crear_capsula(padre, x, y + h * 0.25, z, w - h * 0.55, h * 0.18, color.rgba(1, 1, 1, 0.26))

    btn = Button(
        parent=padre,
        text=texto,
        position=(x, y, z - 0.06),
        scale=(w, h),
        color=color.clear,
        highlight_color=color.rgba(1, 1, 1, 0.10),
        pressed_color=color.rgba(0, 0, 0, 0.14),
        text_color=col_txt
    )

    if btn.text_entity:
        btn.text_entity.scale *= escala_txt
        btn.text_entity.position = (offset_txt_x, 0, -0.01)

    btn.cuerpo_vis = cuerpo
    btn.sombra_vis = sombra_ent
    btn.brillo_vis = brillo_ent
    btn.extras_vis = []

    def mostrar_ocultar(estado):
        btn.enabled = estado
        cuerpo.enabled = estado
        sombra_ent.enabled = estado
        brillo_ent.enabled = estado
        for ex in btn.extras_vis:
            ex.enabled = estado

    btn.set_visible_completo = mostrar_ocultar

    if accion:
        btn.on_click = accion
    return btn


def crear_logo_play(padre, x, y, z, tam=0.038, col=TEXTO_CAFE):
    return crear_triangulo_punta(padre, x, y, z, tam=tam, col=col, rot_z=0)


def crear_logo_trofeo(padre, x, y, z, tam=0.030, col=color.white, col_fondo=BTN_MORADO):
    raiz = Entity(parent=padre, position=(x, y, z))
    Entity(parent=raiz, model='quad', position=(0, tam * 0.22, 0), scale=(tam * 0.85, tam * 0.62), color=col)
    Entity(parent=raiz, model='circle', position=(0, tam * 0.05, 0), scale=(tam * 0.85, tam * 0.56), color=col)
    Entity(parent=raiz, model='circle', position=(-tam * 0.48, tam * 0.25, -0.002), scale=(tam * 0.34, tam * 0.34), color=col_fondo)
    Entity(parent=raiz, model='circle', position=(tam * 0.48, tam * 0.25, -0.002), scale=(tam * 0.34, tam * 0.34), color=col_fondo)
    Entity(parent=raiz, model='quad', position=(0, -tam * 0.32, 0), scale=(tam * 0.24, tam * 0.38), color=col)
    Entity(parent=raiz, model='quad', position=(0, -tam * 0.52, 0), scale=(tam * 0.72, tam * 0.16), color=col)
    return raiz


def crear_logo_info(padre, x, y, z, tam=0.036, col_circulo=TEXTO_AZUL_OSC, col_letra=color.white):
    raiz = Entity(parent=padre, position=(x, y, z))
    Entity(parent=raiz, model='circle', position=(0, 0, 0), scale=(tam, tam), color=col_circulo)
    Text(parent=raiz, text="i", position=(0, 0.002, -0.015), origin=(0, 0), scale=tam * 30.0, color=col_letra)
    return raiz


def crear_logo_salir(padre, x, y, z, tam=0.030, col=TEXTO_ROJO_OSC, col_btn=BTN_ROJO):
    raiz = Entity(parent=padre, position=(x, y, z))
    Entity(parent=raiz, model='quad', position=(-tam * 0.16, 0, 0), scale=(tam * 0.65, tam * 0.92), color=col)
    Entity(parent=raiz, model='quad', position=(-tam * 0.12, 0, -0.002), scale=(tam * 0.42, tam * 0.68), color=col_btn)
    Entity(parent=raiz, model='quad', position=(tam * 0.18, 0, -0.003), scale=(tam * 0.52, tam * 0.16), color=col)
    crear_triangulo_punta(raiz, tam * 0.46, 0, -0.004, tam=tam * 0.42, col=col, rot_z=0)
    return raiz


def crear_logo_reiniciar(padre, x, y, z, tam=0.034, col=color.white, col_btn=None):
    # Flecha circular abierta de reinicio sin fondo extra detrás
    raiz = Entity(parent=padre, position=(x, y, z))
    radio_anillo = tam * 0.56
    grosor_arco = tam * 0.20
    segmentos = 22

    for s in range(segmentos):
        frac = s / float(segmentos - 1)
        ang = math.radians(35.0 + frac * 270.0)
        ax = math.cos(ang) * radio_anillo
        ay = math.sin(ang) * radio_anillo
        Entity(
            parent=raiz,
            model='circle',
            position=(ax, ay, -s * 0.0001),
            scale=(grosor_arco, grosor_arco),
            color=col
        )

    ang_punta = math.radians(42.0)
    px = math.cos(ang_punta) * (radio_anillo * 1.05)
    py = math.sin(ang_punta) * (radio_anillo * 1.05) + tam * 0.08
    crear_triangulo_punta(raiz, px, py, -0.005, tam=tam * 0.56, col=col, rot_z=28.0)
    return raiz


def crear_icono_chevron(padre, x, y, z, direccion=-1, col=color.white):
    raiz = Entity(parent=padre, position=(x, y, z))
    ang_sup = -40 if direccion == -1 else 40
    ang_inf = 40 if direccion == -1 else -40
    Entity(parent=raiz, model='quad', position=(0, 0.007, 0), scale=(0.022, 0.0055), rotation_z=ang_sup, color=col)
    Entity(parent=raiz, model='quad', position=(0, -0.007, 0), scale=(0.022, 0.0055), rotation_z=ang_inf, color=col)
    return raiz


def crear_flor_sakura(padre, x, y, z, tam=0.028):
    f = Entity(parent=padre, position=(x, y, z))
    for ang in range(0, 360, 72):
        rad = math.radians(ang)
        px = math.cos(rad) * (tam * 0.42)
        py = math.sin(rad) * (tam * 0.42)
        Entity(parent=f, model='circle', position=(px, py, 0), scale=(tam * 0.58, tam * 0.58), color=SAKURA_ROSA)
    Entity(parent=f, model='circle', position=(0, 0, -0.005), scale=(tam * 0.32, tam * 0.32), color=SAKURA_CLARO)
    Entity(parent=f, model='circle', position=(0, 0, -0.01), scale=(tam * 0.14, tam * 0.14), color=SAKURA_CENTRO)
    return f


# =====================================================================
# 4. PAISAJE DE FONDO (fondo_menu / fondo_juego + RESPALDO VECTORIAL)
# =====================================================================

fondo_paisaje = Entity(position=(0, 0, 15))
fondo_vectorial = Entity(parent=fondo_paisaje, enabled=True)

tex_menu = _cargar_textura_fondo("fondo_menu")
tex_juego = _cargar_textura_fondo("fondo_juego")

fondo_imagen_ent = None
if tex_menu or tex_juego:
    fondo_imagen_ent = Entity(
        parent=fondo_paisaje,
        model='quad',
        texture=tex_menu or tex_juego,
        position=(0, 0, 0.0),
        scale=(20.2, 11.4),
        color=color.white
    )
    fondo_vectorial.enabled = False

# Escenario vectorial de respaldo si no hay imágenes de fondo
Entity(parent=fondo_vectorial, model='quad', position=(0, 3.3, 0.105), scale=(22, 6.2), color=CIELO_ALTO)
Entity(parent=fondo_vectorial, model='quad', position=(0, 1.1, 0.100), scale=(22, 3.6), color=CIELO_MED_ALTO)
Entity(parent=fondo_vectorial, model='quad', position=(0, -0.7, 0.092), scale=(22, 3.6), color=CIELO_MEDIO)
Entity(parent=fondo_vectorial, model='quad', position=(0, -2.2, 0.084), scale=(22, 2.6), color=CIELO_HORIZONTE)
Entity(parent=fondo_vectorial, model='circle', position=(6.0, 2.9, 0.078), scale=(2.8, 2.8), color=SOL_BRILLO_EXT)
Entity(parent=fondo_vectorial, model='circle', position=(6.0, 2.9, 0.075), scale=(1.6, 1.6), color=SOL_BRILLO)
Entity(parent=fondo_vectorial, model='circle', position=(6.0, 2.9, 0.072), scale=(1.2, 1.2), color=LUNA_CENTRO)
Entity(parent=fondo_vectorial, model='quad', position=(0, -4.0, 0.05), scale=(22, 3.4), color=LAGO_SUPERIOR)
Entity(parent=fondo_vectorial, model='quad', position=(0, -5.0, 0.045), scale=(22, 2.0), color=LAGO_PROFUNDO)

# Pétalos flotantes en UI
petalos_ui_parent = Entity(parent=camera.ui, z=-0.005)
random.seed(10)
for _ in range(10):
    pet = Entity(
        parent=petalos_ui_parent,
        model='circle',
        position=(random.uniform(-0.88, 0.88), random.uniform(-0.48, 0.48), 0),
        scale=(random.uniform(0.006, 0.011), random.uniform(0.004, 0.007)),
        rotation_z=random.uniform(0, 360),
        color=random.choice([SAKURA_ROSA, SAKURA_CLARO])
    )
    pet.vel_y = random.uniform(0.025, 0.055)
    pet.vel_x = random.uniform(-0.020, 0.020)
    pet.fase = random.uniform(0, 6.28)
    petalos_sakura.append(pet)

# Contenedores raíz de cada pantalla/estado
menu_principal_ui = Entity(parent=camera.ui, enabled=True)
menu_estrellas_ui = Entity(parent=camera.ui, enabled=False)
menu_ayuda_ui = Entity(parent=camera.ui, enabled=False)
juego_ui = Entity(parent=camera.ui, enabled=False)
victoria_ui = Entity(parent=camera.ui, enabled=False)
mundo_juego_2d = Entity(enabled=False)


# =====================================================================
# 5. PANTALLA 1: MENÚ PRINCIPAL
# =====================================================================

crear_panel_redondeado(menu_principal_ui, 0, 0.34, 0.12, 0.94, 0.21, SOMBRA_UI, None, radio=0.05)
crear_panel_redondeado(menu_principal_ui, 0, 0.35, 0.10, 0.93, 0.20, BANNER_AZUL, BANNER_BORDE_ORO, radio=0.05)

crear_capsula(menu_principal_ui, -0.32, 0.285, 0.05, 0.21, 0.022, MADERA_OSCURA)
crear_capsula(menu_principal_ui, -0.32, 0.292, 0.04, 0.20, 0.018, MADERA_CLARA)

for px_t in [-0.39, -0.32, -0.25]:
    Entity(parent=menu_principal_ui, model='quad', position=(px_t, 0.348, 0.045), scale=(0.013, 0.105), color=MADERA_CLARA)
    Entity(parent=menu_principal_ui, model='circle', position=(px_t, 0.400, 0.042), scale=(0.013, 0.013), color=MADERA_CLARA)

crear_capsula(menu_principal_ui, -0.32, 0.312, 0.03, 0.095, 0.024, COLORES_DISCOS[2])
crear_capsula(menu_principal_ui, -0.32, 0.336, 0.02, 0.072, 0.022, COLORES_DISCOS[1])
crear_capsula(menu_principal_ui, -0.32, 0.358, 0.01, 0.050, 0.020, COLORES_DISCOS[0])

Text(parent=menu_principal_ui, text="Torre de Hanoi", position=(0.085, 0.370, -0.02), origin=(0, 0), scale=2.70, color=SOMBRA_UI)
Text(parent=menu_principal_ui, text="Torre de Hanoi", position=(0.082, 0.376, -0.04), origin=(0, 0), scale=2.70, color=ORO_BRILLO)
Text(parent=menu_principal_ui, text="Ordena los discos, alcanza la cima", position=(0.082, 0.296, -0.04), origin=(0, 0), scale=1.05, color=c_rgb(230, 236, 255))

X_COL_IZQ = -0.21

btn_iniciar = crear_boton_pildora_menu(
    menu_principal_ui, "Iniciar Juego",
    pos=(X_COL_IZQ, 0.145, 0.02), escala=(0.46, 0.100),
    col_prin=BTN_AMARILLO, col_som=BTN_AMARILLO_S, col_txt=TEXTO_CAFE,
    escala_txt=1.24, offset_txt_x=0.035
)
crear_logo_play(menu_principal_ui, X_COL_IZQ - 0.142, 0.145, -0.08, tam=0.042, col=TEXTO_CAFE)

btn_dif_pildora = crear_boton_pildora_menu(
    menu_principal_ui, "",
    pos=(X_COL_IZQ, 0.020, 0.02), escala=(0.46, 0.104),
    col_prin=BTN_MORADO, col_som=BTN_MORADO_S, col_txt=color.white
)
crear_logo_trofeo(menu_principal_ui, X_COL_IZQ - 0.108, 0.032, -0.08, tam=0.030, col=color.white, col_fondo=BTN_MORADO)
Text(parent=menu_principal_ui, text="Dificultad", position=(X_COL_IZQ + 0.028, 0.038, -0.08), origin=(0, 0), scale=1.22, color=color.white)
lbl_dif_sub = Text(parent=menu_principal_ui, text="Fácil", position=(X_COL_IZQ + 0.028, -0.006, -0.08), origin=(0, 0), scale=0.96, color=ORO_VIVO)

crear_icono_chevron(menu_principal_ui, X_COL_IZQ - 0.188, 0.020, -0.075, direccion=-1, col=color.white)
btn_dif_izq = Button(
    parent=menu_principal_ui, text="",
    position=(X_COL_IZQ - 0.188, 0.020, -0.085), scale=(0.058, 0.085),
    color=color.clear, highlight_color=color.rgba(1, 1, 1, 0.12)
)

crear_icono_chevron(menu_principal_ui, X_COL_IZQ + 0.188, 0.020, -0.075, direccion=1, col=color.white)
btn_dif_der = Button(
    parent=menu_principal_ui, text="",
    position=(X_COL_IZQ + 0.188, 0.020, -0.085), scale=(0.058, 0.085),
    color=color.clear, highlight_color=color.rgba(1, 1, 1, 0.12)
)

btn_estrellas = crear_boton_pildora_menu(
    menu_principal_ui, "Mis Estrellas",
    pos=(X_COL_IZQ, -0.102, 0.02), escala=(0.46, 0.096),
    col_prin=BTN_VERDE, col_som=BTN_VERDE_S, col_txt=TEXTO_VERDE_OSC,
    escala_txt=1.18, offset_txt_x=0.034
)
crear_logo_trofeo(menu_principal_ui, X_COL_IZQ - 0.132, -0.102, -0.08, tam=0.030, col=TEXTO_VERDE_OSC, col_fondo=BTN_VERDE)

btn_como_jugar = crear_boton_pildora_menu(
    menu_principal_ui, "Cómo Jugar",
    pos=(X_COL_IZQ, -0.218, 0.02), escala=(0.41, 0.092),
    col_prin=BTN_AZUL, col_som=BTN_AZUL_S, col_txt=TEXTO_AZUL_OSC,
    escala_txt=1.16, offset_txt_x=0.030
)
crear_logo_info(menu_principal_ui, X_COL_IZQ - 0.122, -0.218, -0.08, tam=0.038, col_circulo=TEXTO_AZUL_OSC, col_letra=color.white)

btn_salir = crear_boton_pildora_menu(
    menu_principal_ui, "Salir",
    pos=(X_COL_IZQ, -0.330, 0.02), escala=(0.31, 0.088),
    col_prin=BTN_ROJO, col_som=BTN_ROJO_S, col_txt=TEXTO_ROJO_OSC,
    escala_txt=1.18, offset_txt_x=0.026,
    accion=application.quit
)
crear_logo_salir(menu_principal_ui, X_COL_IZQ - 0.075, -0.330, -0.08, tam=0.030, col=TEXTO_ROJO_OSC, col_btn=BTN_ROJO)

# Panel derecho de selección rápida de dificultad y nivel
X_PANEL_DER = 0.25

crear_panel_redondeado(menu_principal_ui, X_PANEL_DER, -0.10, 0.08, 0.35, 0.56, SOMBRA_UI, None, radio=0.04)
crear_panel_redondeado(menu_principal_ui, X_PANEL_DER, -0.095, 0.06, 0.34, 0.55, PANEL_OSCURO, BANNER_BORDE_ORO, radio=0.04)

botones_circulares_menu = {}

for idx_d, nom_dif in enumerate(dificultades):
    y_sec = 0.098 - idx_d * 0.168
    cant_niv = cantidad_niveles_dif[nom_dif]

    Text(parent=menu_principal_ui, text=nom_dif, position=(X_PANEL_DER, y_sec + 0.045, -0.03), origin=(0, 0), scale=1.08, color=color.white)
    Text(parent=menu_principal_ui, text=f"({cant_niv} niveles)", position=(X_PANEL_DER, y_sec + 0.020, -0.03), origin=(0, 0), scale=0.72, color=c_rgb(190, 202, 235))

    if idx_d < 2:
        Entity(parent=menu_principal_ui, model='quad', position=(X_PANEL_DER, y_sec - 0.078, 0.01), scale=(0.28, 0.002), color=BANNER_BORDE_ORO)

    botones_circulares_menu[nom_dif] = []

    ancho_total_fila = (cant_niv - 1) * 0.058
    x_inicio_fila = X_PANEL_DER - ancho_total_fila / 2

    for n in range(1, cant_niv + 1):
        cx = x_inicio_fila + (n - 1) * 0.058
        cy = y_sec - 0.022

        borde_c = Entity(parent=menu_principal_ui, model='circle', position=(cx, cy, 0.02), scale=(0.045, 0.045), color=BANNER_BORDE_ORO)
        relleno_c = Entity(parent=menu_principal_ui, model='circle', position=(cx, cy, 0.01), scale=(0.039, 0.039), color=PANEL_INTERNO)

        b_circ = Button(
            parent=menu_principal_ui,
            text=str(n),
            position=(cx, cy, -0.05),
            scale=(0.044, 0.044),
            color=color.clear,
            highlight_color=color.rgba(1, 1, 1, 0.15),
            text_color=color.white
        )

        if b_circ.text_entity:
            b_circ.text_entity.scale *= 0.86

        b_circ.borde_c = borde_c
        b_circ.relleno_c = relleno_c

        def seleccionar_nivel_circular(d_i=idx_d, niv=n):
            global indice_dificultad, nivel_actual
            indice_dificultad = d_i
            nivel_actual = niv
            actualizar_selector_menu()

        b_circ.on_click = seleccionar_nivel_circular
        botones_circulares_menu[nom_dif].append(b_circ)


def actualizar_selector_menu():
    # Resalta el nivel seleccionado y marca los niveles ya completados con estrellas
    global nivel_actual
    dif_actual = dificultades[indice_dificultad]
    max_n_dif = cantidad_niveles_dif[dif_actual]
    if nivel_actual > max_n_dif:
        nivel_actual = max_n_dif

    lbl_dif_sub.text = dif_actual
    btn_dif_pildora.on_click = Func(cambiar_dificultad, 1)

    for nom_dif, lista_btns in botones_circulares_menu.items():
        for i, b_c in enumerate(lista_btns):
            pts = estrellas_progreso[nom_dif][i]
            es_activo = (nom_dif == dif_actual and (i + 1) == nivel_actual)

            if es_activo:
                b_c.relleno_c.color = BTN_AMARILLO
                b_c.borde_c.color = ORO_BRILLO
                b_c.text_color = TEXTO_CAFE
            elif pts > 0:
                b_c.relleno_c.color = c_rgb(52, 72, 132)
                b_c.borde_c.color = ORO_VIVO
                b_c.text_color = ORO_BRILLO
            else:
                b_c.relleno_c.color = PANEL_INTERNO
                b_c.borde_c.color = BANNER_BORDE_ORO
                b_c.text_color = color.white


def cambiar_dificultad(delta):
    global indice_dificultad
    indice_dificultad = (indice_dificultad + delta) % len(dificultades)
    actualizar_selector_menu()


btn_dif_izq.on_click = Func(cambiar_dificultad, -1)
btn_dif_der.on_click = Func(cambiar_dificultad, 1)


# =====================================================================
# 6. PANTALLA 2: TUS ESTRELLAS Y RÉCORDS POR NIVEL
# =====================================================================

crear_panel_redondeado(menu_estrellas_ui, 0, -0.02, 0.12, 0.96, 0.84, SOMBRA_UI, None, radio=0.055)
crear_panel_redondeado(menu_estrellas_ui, 0, -0.01, 0.10, 0.95, 0.83, PANEL_OSCURO, BANNER_BORDE_ORO, radio=0.055)

Entity(parent=menu_estrellas_ui, model='circle', position=(0, 0.39, 0.06), scale=(0.24, 0.18), color=SOL_BRILLO)
estrella_top_grande = crear_estrella_5p(menu_estrellas_ui, pos=(0, 0.39, -0.05), tam=0.145, encendido=True)

Entity(parent=menu_estrellas_ui, model='quad', position=(-0.27, 0.275, 0.05), scale=(0.08, 0.062), rotation_z=8, color=CINTA_PLIEGUE)
Entity(parent=menu_estrellas_ui, model='quad', position=(0.27, 0.275, 0.05), scale=(0.08, 0.062), rotation_z=-8, color=CINTA_PLIEGUE)

crear_capsula(menu_estrellas_ui, 0, 0.285, 0.04, 0.50, 0.076, ORO_SOMBRA)
crear_capsula(menu_estrellas_ui, 0, 0.292, 0.03, 0.50, 0.074, CINTA_ORO)

Text(parent=menu_estrellas_ui, text="Tus Estrellas", position=(0, 0.292, -0.06), origin=(0, 0), scale=1.95, color=TEXTO_CAFE)

crear_estrella_5p(menu_estrellas_ui, pos=(-0.115, 0.195, -0.05), tam=0.066, encendido=True)

lbl_total_estrellas = Text(
    parent=menu_estrellas_ui,
    text="0 / 45",
    position=(0.035, 0.195, -0.06),
    origin=(0, 0),
    scale=2.25,
    color=color.white
)

Text(
    parent=menu_estrellas_ui,
    text="¡Completa niveles en pocos movimientos y supera tus récords de tiempo y pasos!",
    position=(0, 0.132, -0.06),
    origin=(0, 0),
    scale=0.84,
    color=c_rgb(215, 225, 250)
)

ui_columnas_estrellas = {}

for idx_c, nom_dif in enumerate(dificultades):
    cx_col = -0.285 + idx_c * 0.285
    cy_col = -0.085
    col_hdr = colores_hdr_dif[idx_c]

    crear_panel_redondeado(menu_estrellas_ui, cx_col, cy_col, 0.06, 0.255, 0.365, PANEL_INTERNO, col_hdr, radio=0.03)
    crear_panel_redondeado(menu_estrellas_ui, cx_col, cy_col + 0.145, 0.04, 0.250, 0.072, col_hdr, None, radio=0.025)

    Text(parent=menu_estrellas_ui, text=nom_dif, position=(cx_col, cy_col + 0.150, -0.05), origin=(0, 0), scale=1.18, color=color.white)

    crear_estrella_5p(menu_estrellas_ui, pos=(cx_col - 0.045, cy_col + 0.082, -0.05), tam=0.038, encendido=True)

    lbl_sub_col = Text(parent=menu_estrellas_ui, text="0 / 15", position=(cx_col + 0.022, cy_col + 0.082, -0.05), origin=(0, 0), scale=1.05, color=color.white)

    Entity(parent=menu_estrellas_ui, model='quad', position=(cx_col, cy_col + 0.048, 0.02), scale=(0.22, 0.002), color=BANNER_BORDE_ORO)

    filas_estrellas_col = []

    for n_fila in range(5):
        fy = (cy_col + 0.018) - n_fila * 0.042

        Entity(parent=menu_estrellas_ui, model='circle', position=(cx_col - 0.098, fy, 0.01), scale=(0.028, 0.028), color=col_hdr)
        Entity(parent=menu_estrellas_ui, model='circle', position=(cx_col - 0.098, fy, 0.00), scale=(0.023, 0.023), color=PANEL_OSCURO)
        Text(parent=menu_estrellas_ui, text=str(n_fila + 1), position=(cx_col - 0.098, fy, -0.05), origin=(0, 0), scale=0.74, color=color.white)

        estrellas_nivel_ui = []
        for s_idx in range(MAX_ESTRELLAS_NIVEL):
            sx_e = (cx_col - 0.058) + s_idx * 0.034
            est_item = crear_estrella_5p(menu_estrellas_ui, pos=(sx_e, fy, -0.05), tam=0.031, encendido=False, con_sombra=False)
            estrellas_nivel_ui.append(est_item)

        lbl_rec_fila = Text(
            parent=menu_estrellas_ui,
            text="--",
            position=(cx_col + 0.074, fy, -0.05),
            origin=(0, 0),
            scale=0.66,
            color=ORO_BRILLO
        )

        filas_estrellas_col.append((estrellas_nivel_ui, lbl_rec_fila))

    ui_columnas_estrellas[nom_dif] = (lbl_sub_col, filas_estrellas_col)


def actualizar_vista_estrellas():
    # Refresca el conteo total de estrellas, por dificultad y los récords de cada nivel
    suma_total = 0

    for nom_dif in dificultades:
        pts_lista = estrellas_progreso[nom_dif]
        rec_lista = records_por_nivel[nom_dif]
        sub_suma = sum(pts_lista)
        suma_total += sub_suma

        lbl_sub_col, filas_estrellas_col = ui_columnas_estrellas[nom_dif]
        lbl_sub_col.text = f"{sub_suma} / {MAX_ESTRELLAS_DIF}"

        for idx_niv, (tri_estrellas, lbl_rec) in enumerate(filas_estrellas_col):
            ganadas = pts_lista[idx_niv]
            for s_i, est_ent in enumerate(tri_estrellas):
                est_ent.set_encendido(s_i < ganadas)

            rec = rec_lista[idx_niv]
            if rec["mejor_movs"] is not None and rec["mejor_tiempo"] is not None:
                lbl_rec.text = f"{rec['mejor_movs']}m·{formatear_mm_ss(rec['mejor_tiempo'])}"
            else:
                lbl_rec.text = "--"

    lbl_total_estrellas.text = f"{suma_total} / {MAX_ESTRELLAS_TOTAL}"


btn_volver_estrellas = crear_boton_pildora_menu(
    menu_estrellas_ui, "Volver al Menú",
    pos=(0, -0.345, 0.02), escala=(0.44, 0.090),
    col_prin=BTN_MORADO, col_som=BTN_MORADO_S, col_txt=color.white,
    escala_txt=1.18, offset_txt_x=0.0
)


# =====================================================================
# 7. PANTALLA 3: CÓMO JUGAR
# =====================================================================

crear_panel_redondeado(menu_ayuda_ui, 0, 0, 0.10, 0.88, 0.74, PANEL_OSCURO, BANNER_BORDE_ORO, radio=0.05)
crear_capsula(menu_ayuda_ui, 0, 0.27, 0.03, 0.44, 0.072, CINTA_ORO)

Text(parent=menu_ayuda_ui, text="Cómo Jugar", position=(0, 0.27, -0.06), origin=(0, 0), scale=1.85, color=TEXTO_CAFE)

Text(
    parent=menu_ayuda_ui,
    text=(
        "1. Arrastra el disco superior de una torre a otra, o haz CLIC para\n"
        "   levantarlo y CLIC en otra torre para soltarlo.\n\n"
        "2. Regla de oro: Nunca coloques un disco grande sobre uno pequeño.\n\n"
        "3. Usa 'Contrarreloj' para jugar contra el reloj y 'Reiniciar'\n"
        "   si necesitas volver a empezar el nivel.\n\n"
        "4. Lleva todos los discos a la Torre C para guardar tu récord y estrellas."
    ),
    position=(0, 0.01, -0.06),
    origin=(0, 0),
    scale=0.98,
    color=color.white
)

btn_volver_ayuda = crear_boton_pildora_menu(
    menu_ayuda_ui, "Volver al Menú",
    pos=(0, -0.265, 0.02), escala=(0.42, 0.088),
    col_prin=BTN_MORADO, col_som=BTN_MORADO_S, col_txt=color.white,
    escala_txt=1.18, offset_txt_x=0.0
)


# =====================================================================
# 8. TABLERO, POSTES, PLACAS, BARRAS HUD Y MODAL DE VICTORIA
# =====================================================================

crear_capsula(mundo_juego_2d, 0, -2.18, 0.94, 13.7, 1.06, MADERA_SOMBRA)
crear_capsula(mundo_juego_2d, 0, -2.12, 0.90, 13.5, 0.94, MADERA_OSCURA)
crear_capsula(mundo_juego_2d, 0, -2.07, 0.86, 13.3, 0.84, MADERA_CLARA)
crear_capsula(mundo_juego_2d, 0, -1.78, 0.84, 12.8, 0.14, MADERA_LUZ)

crear_flor_sakura(mundo_juego_2d, -5.85, -2.07, 0.78, tam=0.26)
crear_flor_sakura(mundo_juego_2d, -5.55, -2.07, 0.78, tam=0.18)
crear_flor_sakura(mundo_juego_2d, 5.85, -2.07, 0.78, tam=0.26)
crear_flor_sakura(mundo_juego_2d, 5.55, -2.07, 0.78, tam=0.18)

etiquetas_torres = ["Torre A", "Torre B", "Torre C"]

ALTURA_POSTE = 3.85
ANCHO_POSTE = 0.56

for i, x in enumerate(posiciones_x):
    # Placa inferior, anillo dorado y poste con sombra/brillo de cada torre
    crear_capsula(mundo_juego_2d, x, -2.09, 0.77, 2.38, 0.54, ORO_PLACA_S)
    placa = crear_capsula(mundo_juego_2d, x, -2.08, 0.75, 2.30, 0.48, PLACA_TORRE_FONDO)

    crear_flor_sakura(mundo_juego_2d, x - 0.68, -2.08, 0.72, tam=0.19)

    Text(
        parent=placa,
        text=etiquetas_torres[i],
        position=(0.14, 0.02, -0.1),
        origin=(0, 0),
        scale=13.5,
        color=color.white
    )

    crear_capsula(mundo_juego_2d, x, -1.53, 0.76, 2.55, 0.28, ORO_PLACA_S)
    anillo = crear_capsula(mundo_juego_2d, x, -1.47, 0.70, 2.45, 0.26, ORO_PLACA)
    anillos_base.append(anillo)

    Y_CENTRO = -1.48 + (ALTURA_POSTE / 2)
    Y_TOPE = -1.48 + ALTURA_POSTE

    Entity(parent=mundo_juego_2d, model="quad", position=(x, Y_CENTRO, 0.66), scale=(ANCHO_POSTE, ALTURA_POSTE), color=MADERA_CLARA)
    Entity(parent=mundo_juego_2d, model="quad", position=(x - 0.18, Y_CENTRO, 0.65), scale=(0.14, ALTURA_POSTE), color=MADERA_LUZ)
    Entity(parent=mundo_juego_2d, model="quad", position=(x + 0.18, Y_CENTRO, 0.65), scale=(0.16, ALTURA_POSTE), color=MADERA_OSCURA)
    Entity(parent=mundo_juego_2d, model="quad", position=(x - 0.05, Y_CENTRO, 0.645), scale=(0.03, ALTURA_POSTE * 0.92), color=MADERA_GRABADO)

    crear_capsula(mundo_juego_2d, x, Y_TOPE + 0.01, 0.64, ANCHO_POSTE + 0.14, 0.22, ORO_TOPE_POSTE)

    # Indicador visual de posición destino (verde si es válido, rojo si no)
    ghost = Entity(
        parent=mundo_juego_2d,
        model="quad",
        position=(x, BASE_DISCOS_Y, 0.25),
        scale=(2.2, ALTO_DISCO - 0.04),
        color=c_rgb(100, 235, 120, 120),
        enabled=False
    )
    hologramas_postes.append(ghost)

halo_seleccion = Entity(
    parent=mundo_juego_2d,
    model="quad",
    position=(0, 0, 0.18),
    scale=(2.0, ALTO_DISCO + 0.10),
    color=c_rgb(255, 225, 110, 85),
    enabled=False
)

# Barra superior con nivel, tiempo, movimientos, estrellas en vivo y controles
crear_panel_redondeado(juego_ui, 0, 0.445, 0.08, 1.78, 0.078, BANNER_AZUL, BANNER_BORDE_ORO, radio=0.030)

nivel_text = Text(parent=juego_ui, text="Fácil - Nivel 1", position=(-0.69, 0.445, -0.06), origin=(0, 0), scale=1.00, color=ORO_BRILLO)
temporizador = Text(parent=juego_ui, text="Tiempo: 00:00", position=(-0.39, 0.445, -0.06), origin=(0, 0), scale=0.98, color=color.white)
contador = Text(parent=juego_ui, text="Movs: 0", position=(-0.15, 0.445, -0.06), origin=(0, 0), scale=0.98, color=color.white)

for s_i in range(3):
    est_h = crear_estrella_5p(juego_ui, pos=(-0.01 + s_i * 0.034, 0.445, -0.06), tam=0.034, encendido=True, con_sombra=True)
    estrellas_hud_vivo.append(est_h)

discos_text = Text(parent=juego_ui, text="Discos: 3 (Meta: 7)", position=(0.24, 0.445, -0.06), origin=(0, 0), scale=0.95, color=color.white)

btn_reloj_hud = Button(
    parent=juego_ui,
    text="Reloj: OFF",
    position=(0.47, 0.445, -0.06),
    scale=(0.135, 0.046),
    color=BTN_AZUL,
    highlight_color=color.rgba(0.28, 0.62, 0.98, 1),
    text_color=color.white
)
if btn_reloj_hud.text_entity:
    btn_reloj_hud.text_entity.scale *= 0.68

btn_musica_hud = Button(
    parent=juego_ui,
    text="Música: ON",
    position=(0.625, 0.445, -0.06),
    scale=(0.150, 0.046),
    color=BTN_MORADO,
    highlight_color=color.rgba(0.56, 0.24, 0.84, 1),
    text_color=color.white
)
if btn_musica_hud.text_entity:
    btn_musica_hud.text_entity.scale *= 0.68

btn_silencio_total_hud = Button(
    parent=juego_ui,
    text="Audio: ON",
    position=(0.785, 0.445, -0.06),
    scale=(0.145, 0.046),
    color=BTN_VERDE,
    highlight_color=color.rgba(0.48, 0.85, 0.28, 1),
    text_color=color.white
)
if btn_silencio_total_hud.text_entity:
    btn_silencio_total_hud.text_entity.scale *= 0.68


def _refrescar_botones_audio():
    # Actualiza el texto y color de los botones de música y silencio total
    if musica_silenciada:
        btn_musica_hud.text = "Música: OFF"
        btn_musica_hud.color = PANEL_INTERNO
        btn_musica_hud.text_color = c_rgb(210, 215, 235)
    else:
        btn_musica_hud.text = "Música: ON"
        btn_musica_hud.color = BTN_MORADO
        btn_musica_hud.text_color = color.white

    if silencio_completo:
        btn_silencio_total_hud.text = "MUTE ALL"
        btn_silencio_total_hud.color = BTN_ROJO
        btn_silencio_total_hud.text_color = color.white
    else:
        btn_silencio_total_hud.text = "Audio: ON"
        btn_silencio_total_hud.color = BTN_VERDE
        btn_silencio_total_hud.text_color = color.white


def alternar_silencio_musica():
    global musica_silenciada
    musica_silenciada = not musica_silenciada
    _refrescar_botones_audio()
    actualizar_musica_fondo()


def alternar_silencio_completo():
    global silencio_completo, _id_secuencia_estrellas, _id_corte_sfx
    silencio_completo = not silencio_completo
    if silencio_completo:
        _id_secuencia_estrellas += 1
        _id_corte_sfx += 1
        if sfx_estrellas is not None:
            sfx_estrellas.stop()
        for snd in SONIDOS.values():
            if snd is not None:
                snd.stop()
    _refrescar_botones_audio()
    actualizar_musica_fondo()


btn_musica_hud.on_click = alternar_silencio_musica
btn_silencio_total_hud.on_click = alternar_silencio_completo

# Banner de mensajes y retroalimentación al jugador
crear_panel_redondeado(juego_ui, 0, 0.352, 0.08, 1.04, 0.068, BANNER_AZUL, BANNER_BORDE_ORO, radio=0.034)
crear_logo_info(juego_ui, -0.44, 0.352, -0.06, tam=0.034, col_circulo=BTN_AZUL, col_letra=color.white)
crear_flor_sakura(juego_ui, -0.525, 0.352, -0.05, tam=0.022)
crear_flor_sakura(juego_ui, 0.525, 0.352, -0.05, tam=0.022)

mensaje = Text(
    parent=juego_ui,
    text="Arrastra los discos o haz clic entre torres hacia la Torre C",
    position=(0.03, 0.352, -0.06),
    origin=(0, 0),
    scale=1.00,
    color=color.white
)

# Botones inferiores de partida
boton_menu_juego = crear_boton_pildora_menu(
    juego_ui, "Menú",
    pos=(-0.62, -0.43, 0.02), escala=(0.220, 0.080),
    col_prin=BTN_MORADO, col_som=BTN_MORADO_S, col_txt=color.white,
    escala_txt=1.04, offset_txt_x=0.0
)

boton_reiniciar = crear_boton_pildora_menu(
    juego_ui, "Reiniciar",
    pos=(0.0, -0.43, 0.02), escala=(0.245, 0.080),
    col_prin=BTN_VERDE, col_som=BTN_VERDE_S, col_txt=color.white,
    escala_txt=1.04, offset_txt_x=0.028
)
logo_reiniciar_ent = crear_logo_reiniciar(juego_ui, -0.084, -0.43, -0.08, tam=0.034, col=color.white)
boton_reiniciar.extras_vis.append(logo_reiniciar_ent)

boton_auto = crear_boton_pildora_menu(
    juego_ui, "Auto-Resolver",
    pos=(0.60, -0.43, 0.02), escala=(0.255, 0.080),
    col_prin=BTN_AMARILLO, col_som=BTN_AMARILLO_S, col_txt=TEXTO_CAFE,
    escala_txt=1.00, offset_txt_x=0.025
)
logo_auto_ent = crear_logo_play(juego_ui, 0.506, -0.43, -0.08, tam=0.030, col=TEXTO_CAFE)
boton_auto.extras_vis.append(logo_auto_ent)


# --- MODAL / OVERLAY DE VICTORIA (estrellas_nivel.png EN RAÍZ) ---
ESCALA_FINAL_ESTRELLAS_VICTORIA = Vec3(0.46, 0.21, 1.0)

Entity(parent=victoria_ui, model='circle', position=(0, 0.145, 0.02), scale=(0.56, 0.36), color=c_rgb(255, 224, 96, 85))

if tex_estrellas_nivel is not None:
    ent_estrellas_victoria = Entity(
        parent=camera.ui,
        model='quad',
        texture=tex_estrellas_nivel,
        position=(0.0, 0.155, -0.075),
        scale=0,
        color=color.white,
        enabled=False
    )
else:
    ent_estrellas_victoria = Entity(parent=camera.ui, position=(0.0, 0.155, -0.075), scale=0, enabled=False)
    for px_f, py_f, tam_f in [(-0.14, -0.02, 0.13), (0.0, 0.02, 0.16), (0.14, -0.02, 0.13)]:
        crear_estrella_5p(ent_estrellas_victoria, pos=(px_f, py_f, 0), tam=tam_f, encendido=True, con_sombra=True)

Entity(parent=victoria_ui, model='quad', position=(-0.355, -0.012, 0.01), scale=(0.11, 0.072), rotation_z=-10, color=CINTA_ROJA_S)
Entity(parent=victoria_ui, model='quad', position=(0.355, -0.012, 0.01), scale=(0.11, 0.072), rotation_z=10, color=CINTA_ROJA_S)

crear_panel_redondeado(victoria_ui, 0, -0.002, -0.01, 0.64, 0.098, CINTA_ROJA, BANNER_BORDE_ORO, radio=0.022)
crear_flor_sakura(victoria_ui, -0.295, 0.018, -0.05, tam=0.024)
crear_flor_sakura(victoria_ui, -0.272, -0.002, -0.05, tam=0.019)
crear_flor_sakura(victoria_ui, 0.295, 0.018, -0.05, tam=0.024)
crear_flor_sakura(victoria_ui, 0.272, -0.002, -0.05, tam=0.019)

Text(parent=victoria_ui, text="¡Nivel Completado!", position=(0.003, -0.005, -0.05), origin=(0, 0), scale=1.72, color=SOMBRA_UI)
Text(parent=victoria_ui, text="¡Nivel Completado!", position=(0.0, 0.001, -0.06), origin=(0, 0), scale=1.72, color=ORO_BRILLO)

crear_panel_redondeado(victoria_ui, 0, -0.132, -0.01, 0.86, 0.088, PANEL_OSCURO, BANNER_BORDE_ORO, radio=0.024)

lbl_resumen_victoria = Text(
    parent=victoria_ui,
    text="",
    position=(0.0, -0.132, -0.065),
    origin=(0, 0),
    scale=0.88,
    color=color.white
)

# Botones en pantalla de victoria: Continuar y Reiniciar
Entity(parent=victoria_ui, model='circle', position=(-0.18, -0.325, 0.03), scale=(0.40, 0.14), color=c_rgb(255, 220, 80, 95))
boton_siguiente = crear_boton_pildora_menu(
    victoria_ui, "Continuar",
    pos=(-0.18, -0.325, -0.01), escala=(0.32, 0.088),
    col_prin=BTN_VERDE, col_som=BTN_VERDE_S, col_txt=color.white,
    escala_txt=1.18, offset_txt_x=0.026
)
crear_logo_play(victoria_ui, -0.268, -0.325, -0.09, tam=0.034, col=color.white)

boton_reiniciar_victoria = crear_boton_pildora_menu(
    victoria_ui, "Reiniciar",
    pos=(0.18, -0.325, -0.01), escala=(0.30, 0.088),
    col_prin=BTN_VERDE, col_som=BTN_VERDE_S, col_txt=color.white,
    escala_txt=1.18, offset_txt_x=0.028
)
logo_reiniciar_victoria = crear_logo_reiniciar(victoria_ui, 0.095, -0.325, -0.09, tam=0.034, col=color.white)
boton_reiniciar_victoria.extras_vis.append(logo_reiniciar_victoria)


# =====================================================================
# 9. LÓGICA DE JUEGO, CONTRARRELOJ, RÉCORDS, DEMO Y ARRASTRE
# =====================================================================

def _actualizar_fondo_segun_modo(es_partida):
    # Alterna entre textura de menú y textura de juego si existen
    if fondo_imagen_ent is None:
        return
    if es_partida and tex_juego:
        fondo_imagen_ent.texture = tex_juego
    elif not es_partida and tex_menu:
        fondo_imagen_ent.texture = tex_menu


def limpiar_tareas_demo():
    # Cancela cualquier secuencia automática pendiente
    global id_demo_actual
    id_demo_actual += 1
    for t in tareas_demo:
        destroy(t)
    tareas_demo.clear()


def _refrescar_texto_reloj():
    # Muestra el tiempo transcurrido o restante en formato MM:SS
    if modo_contrarreloj:
        temporizador.text = f"Tiempo: {formatear_mm_ss(tiempo_restante)}"
        temporizador.color = BTN_ROJO if tiempo_restante <= 10.0 else ORO_BRILLO
    else:
        temporizador.text = f"Tiempo: {formatear_mm_ss(tiempo)}"
        temporizador.color = color.white


def alternar_modo_contrarreloj():
    # Activa o desactiva el modo contrarreloj y reconstruye el nivel actual
    global modo_contrarreloj
    if modo_auto_activo:
        return
    modo_contrarreloj = not modo_contrarreloj
    btn_reloj_hud.text = "Reloj: ON" if modo_contrarreloj else "Reloj: OFF"
    btn_reloj_hud.color = BTN_AMARILLO if modo_contrarreloj else BTN_AZUL
    btn_reloj_hud.text_color = TEXTO_CAFE if modo_contrarreloj else color.white
    construir_nivel()


def calcular_estrellas_actuales():
    # Calcula las estrellas según los movimientos realizados frente al óptimo (2^n - 1)
    mov_optimos = (2 ** NUM_DISCOS) - 1
    lim_3 = max(mov_optimos + 3, int(mov_optimos * 1.40))
    lim_2 = max(mov_optimos + 10, int(mov_optimos * 2.25))

    if movimientos <= lim_3:
        return 3
    elif movimientos <= lim_2:
        return 2
    return 1


def actualizar_estrellas_hud():
    est_act = calcular_estrellas_actuales()
    for i, e_ui in enumerate(estrellas_hud_vivo):
        e_ui.set_encendido(i < est_act)


def obtener_mouse_mundo():
    return mouse.x * camera.fov, mouse.y * camera.fov


def calcular_y_disco(indice_en_torre):
    return BASE_DISCOS_Y + indice_en_torre * ALTO_DISCO


def crear_onda_choque(x, y, col_disco):
    onda = Entity(
        parent=mundo_juego_2d,
        model="circle",
        position=(x, y, 0.3),
        scale=(0.5, 0.16),
        color=c_rgb(int(col_disco.r * 255), int(col_disco.g * 255), int(col_disco.b * 255), 165)
    )
    ondas_choque.append(onda)


def lanzar_fuegos_artificiales():
    # Genera partículas celebratorias sobre las tres torres al completar un nivel
    for cx in posiciones_x:
        for _ in range(8):
            ang = random.uniform(0, math.pi * 2)
            vel = random.uniform(2.2, 5.2)

            p = Entity(
                parent=mundo_juego_2d,
                model="circle",
                position=(cx, 0.6, -0.2),
                scale=(0.22, 0.22),
                color=random.choice(COLORES_DISCOS)
            )
            p.vx = math.cos(ang) * vel
            p.vy = math.sin(ang) * vel + 1.8
            p.vida = random.uniform(0.65, 1.05)

            particulas_efecto.append(p)


def _ocultar_victoria():
    victoria_ui.enabled = False
    ent_estrellas_victoria.enabled = False
    ent_estrellas_victoria.scale = 0
    if mundo_juego_2d.enabled and not modo_auto_activo:
        boton_reiniciar.set_visible_completo(True)
    actualizar_musica_fondo()


def mostrar_modal_victoria(cant_estrellas, texto_resumen="", es_auto=False):
    # Muestra el modal de victoria, anima las estrellas con rebote y dispara el audio de estrellas
    boton_reiniciar.set_visible_completo(False)
    boton_auto.set_visible_completo(False)
    victoria_ui.enabled = True
    lbl_resumen_victoria.text = texto_resumen
    actualizar_musica_fondo()

    if cant_estrellas <= 0:
        ent_estrellas_victoria.color = c_rgb(120, 128, 152, 225)
    elif cant_estrellas == 1:
        ent_estrellas_victoria.color = c_rgb(205, 192, 160, 245)
    elif cant_estrellas == 2:
        ent_estrellas_victoria.color = c_rgb(235, 225, 195, 250)
    else:
        ent_estrellas_victoria.color = color.white

    ent_estrellas_victoria.enabled = True
    ent_estrellas_victoria.scale = 0
    ent_estrellas_victoria.animate_scale(
        ESCALA_FINAL_ESTRELLAS_VICTORIA,
        duration=0.45,
        curve=curve.out_back
    )
    reproducir_efecto_estrellas(cant_estrellas, es_auto=es_auto)


def _registrar_record_nivel(dif_nom, niv_idx, movs_hechos, tiempo_empleado):
    # Actualiza mejor cantidad de movimientos y mejor tiempo del nivel
    rec = records_por_nivel[dif_nom][niv_idx]
    es_nuevo_record = False

    if rec["mejor_movs"] is None or movs_hechos < rec["mejor_movs"]:
        rec["mejor_movs"] = movs_hechos
        es_nuevo_record = True

    if rec["mejor_tiempo"] is None or tiempo_empleado < rec["mejor_tiempo"]:
        rec["mejor_tiempo"] = round(tiempo_empleado, 2)
        es_nuevo_record = True

    return es_nuevo_record


def _fallo_contrarreloj():
    # Bloquea la partida al agotarse el tiempo en modo contrarreloj
    global juego_terminado, cronometro_activo, disco_arrastrado, disco_seleccionado_clic, torre_origen_clic
    juego_terminado = True
    cronometro_activo = False
    disco_arrastrado = None
    disco_seleccionado_clic = None
    torre_origen_clic = None
    halo_seleccion.enabled = False
    for g in hologramas_postes:
        g.enabled = False
    reproducir_sonido("error")
    mensaje.text = "¡Se acabó el tiempo contrarreloj! Pulsa Reiniciar para reintentar"
    mensaje.color = BTN_ROJO
    boton_auto.set_visible_completo(False)


def ejecutar_movimiento_logico(idx_origen, idx_destino, es_demo=False):
    # Valida y aplica el movimiento de un disco superior entre dos torres
    global movimientos

    if idx_origen is None or idx_destino is None or idx_origen == idx_destino:
        return False
    if len(torres[idx_origen]) == 0:
        return False

    disco_mover = torres[idx_origen][-1]
    torre_dest = torres[idx_destino]

    if len(torre_dest) > 0 and torre_dest[-1].valor <= disco_mover.valor:
        return False

    torres[idx_origen].pop()
    torres[idx_destino].append(disco_mover)

    nueva_y = calcular_y_disco(len(torres[idx_destino]) - 1)
    disco_mover.target_pos = Vec3(
        posiciones_x[idx_destino],
        nueva_y,
        0.1 - len(torres[idx_destino]) * 0.01
    )

    movimientos += 1
    contador.text = f"Movs: {movimientos}"
    actualizar_estrellas_hud()
    crear_onda_choque(posiciones_x[idx_destino], nueva_y, disco_mover.color_base)

    if not es_demo:
        reproducir_sonido("colocar")
        mensaje.text = f"Disco colocado en {etiquetas_torres[idx_destino]}"
        mensaje.color = BTN_VERDE
        verificar_victoria()

    return True


def _generar_secuencia_hanoi(n, origen, auxiliar, destino, pasos):
    # Algoritmo recursivo clásico de Torres de Hanói
    if n <= 0:
        return
    _generar_secuencia_hanoi(n - 1, origen, destino, auxiliar, pasos)
    pasos.append((origen, destino))
    _generar_secuencia_hanoi(n - 1, auxiliar, origen, destino, pasos)


def iniciar_demo_resolucion():
    # Ejecuta la solución óptima paso a paso sin otorgar estrellas ni récords
    global modo_auto_activo, cronometro_activo, juego_terminado, id_demo_actual
    global disco_arrastrado, torre_origen_arrastre, disco_seleccionado_clic, torre_origen_clic

    if modo_auto_activo or juego_terminado:
        return

    construir_nivel()
    modo_auto_activo = True
    cronometro_activo = False
    disco_arrastrado = None
    torre_origen_arrastre = None
    disco_seleccionado_clic = None
    torre_origen_clic = None
    halo_seleccion.enabled = False

    boton_auto.set_visible_completo(False)
    actualizar_musica_fondo()

    id_demo_actual += 1
    token_demo = id_demo_actual

    pasos = []
    _generar_secuencia_hanoi(NUM_DISCOS, 0, 1, 2, pasos)

    intervalo = 0.36 if NUM_DISCOS <= 5 else 0.20
    mensaje.text = f"Demostración automática ({len(pasos)} pasos óptimos)..."
    mensaje.color = BTN_VERDE

    for idx_paso, (o_t, d_t) in enumerate(pasos):
        def _aplicar_paso(orig=o_t, dest=d_t, es_ultimo=(idx_paso == len(pasos) - 1), tok=token_demo):
            global modo_auto_activo, juego_terminado
            if tok != id_demo_actual or not mundo_juego_2d.enabled:
                return
            ejecutar_movimiento_logico(orig, dest, es_demo=True)
            if es_ultimo:
                modo_auto_activo = False
                juego_terminado = True
                lanzar_fuegos_artificiales()
                reproducir_sonido("victoria")
                mensaje.text = "Demostración completada (no suma estrellas)"
                mensaje.color = ORO_VIVO
                mostrar_modal_victoria(0, "Modo Auto-Resolver: 0 estrellas | Sin registro de récord", es_auto=True)

        seq_entity = Entity()
        invoke(_aplicar_paso, delay=(idx_paso + 1) * intervalo)
        tareas_demo.append(seq_entity)


def construir_nivel():
    # Limpia entidades anteriores y crea los discos del nivel actual en la Torre A
    global NUM_DISCOS, ALTO_DISCO, movimientos, tiempo, tiempo_restante
    global cronometro_activo, juego_terminado, modo_auto_activo
    global disco_arrastrado, torre_origen_arrastre, disco_seleccionado_clic, torre_origen_clic

    limpiar_tareas_demo()
    _ocultar_victoria()

    for d in todos_discos:
        destroy(d)
    todos_discos.clear()

    for onda in ondas_choque:
        destroy(onda)
    ondas_choque.clear()

    for p in particulas_efecto:
        destroy(p)
    particulas_efecto.clear()

    for t in torres:
        t.clear()

    for g in hologramas_postes:
        g.enabled = False

    halo_seleccion.enabled = False
    disco_arrastrado = None
    torre_origen_arrastre = None
    disco_seleccionado_clic = None
    torre_origen_clic = None
    modo_auto_activo = False

    dif_nombre = dificultades[indice_dificultad]
    NUM_DISCOS = config_discos[dif_nombre][nivel_actual - 1]
    ALTO_DISCO = 0.40 if NUM_DISCOS >= 7 else 0.46

    mov_optimos = (2 ** NUM_DISCOS) - 1

    movimientos = 0
    tiempo = 0.0
    tiempo_restante = obtener_limite_contrarreloj(NUM_DISCOS)
    cronometro_activo = False
    juego_terminado = False

    nivel_text.text = f"{dif_nombre} - Nivel {nivel_actual}"
    _refrescar_texto_reloj()
    contador.text = "Movs: 0"
    discos_text.text = f"Discos: {NUM_DISCOS} (Meta: {mov_optimos})"
    mensaje.text = "Arrastra los discos o haz clic entre torres hacia la Torre C"
    mensaje.color = color.white

    actualizar_estrellas_hud()
    boton_reiniciar.set_visible_completo(True)
    boton_auto.set_visible_completo(True)

    ancho_max = 3.30
    ancho_min = 1.25
    paso = (ancho_max - ancho_min) / max(1, NUM_DISCOS - 1)

    for i in range(NUM_DISCOS):
        tam_val = NUM_DISCOS - i
        ancho_d = ancho_min + (tam_val - 1) * paso
        col_d = COLORES_DISCOS[(tam_val - 1) % len(COLORES_DISCOS)]
        col_borde_d = COLORES_BORDE_DISCOS[(tam_val - 1) % len(COLORES_BORDE_DISCOS)]
        y_pos = calcular_y_disco(i)
        alto_visual = ALTO_DISCO - 0.02

        disco = Entity(
            parent=mundo_juego_2d,
            model="quad",
            position=(posiciones_x[0], y_pos, 0.1 - i * 0.01),
            scale=(ancho_d, alto_visual),
            color=col_d
        )

        disco.valor = tam_val
        disco.ancho_propio = ancho_d
        disco.color_base = col_d
        disco.target_pos = Vec3(posiciones_x[0], y_pos, 0.1 - i * 0.01)

        r_cap = alto_visual / ancho_d

        Entity(parent=disco, model="quad", position=(0, -0.04, 0.015), scale=(1.01, 1.08), color=col_borde_d)
        Entity(parent=disco, model="circle", position=(-0.5, 0, 0.008), scale=(r_cap, 1.0), color=col_d)
        Entity(parent=disco, model="circle", position=(0.5, 0, 0.008), scale=(r_cap, 1.0), color=col_d)
        Entity(parent=disco, model="quad", position=(0, 0.24, -0.01), scale=(0.88, 0.22), color=color.rgba(1, 1, 1, 0.32))

        torres[0].append(disco)
        todos_discos.append(disco)


def verificar_victoria():
    # Comprueba si todos los discos están ordenados en la Torre C y guarda progreso
    global juego_terminado, cronometro_activo

    if len(torres[2]) == NUM_DISCOS:
        juego_terminado = True
        cronometro_activo = False

        est_ganadas = calcular_estrellas_actuales()
        if modo_contrarreloj and est_ganadas < 3:
            est_ganadas = min(3, est_ganadas + 1)

        dif_nom = dificultades[indice_dificultad]
        niv_idx = nivel_actual - 1

        if est_ganadas > estrellas_progreso[dif_nom][niv_idx]:
            estrellas_progreso[dif_nom][niv_idx] = est_ganadas

        tiempo_final = (obtener_limite_contrarreloj(NUM_DISCOS) - tiempo_restante) if modo_contrarreloj else tiempo
        nuevo_rec = _registrar_record_nivel(dif_nom, niv_idx, movimientos, tiempo_final)
        guardar_progreso()

        actualizar_selector_menu()
        actualizar_vista_estrellas()
        lanzar_fuegos_artificiales()
        reproducir_sonido("victoria")

        mensaje.text = f"¡Nivel Completado! Obtuviste {est_ganadas} / 3 Estrellas"
        mensaje.color = ORO_VIVO

        rec_actual = records_por_nivel[dif_nom][niv_idx]
        etiqueta_rec = "  ★ ¡NUEVO RÉCORD!" if nuevo_rec else ""
        resumen_txt = (
            f"Estrellas: {est_ganadas}/3  |  Movs: {movimientos}  |  Tiempo: {formatear_mm_ss(tiempo_final)}"
            f"  |  Récord: {rec_actual['mejor_movs']}m · {formatear_mm_ss(rec_actual['mejor_tiempo'])}{etiqueta_rec}"
        )

        mostrar_modal_victoria(est_ganadas, resumen_txt, es_auto=False)


# =====================================================================
# 10. NAVEGACIÓN ENTRE PANTALLAS Y CONTROL DEL MOUSE / TECLADO
# =====================================================================

def mostrar_menu_principal():
    limpiar_tareas_demo()
    _actualizar_fondo_segun_modo(False)
    halo_seleccion.enabled = False
    victoria_ui.enabled = False
    ent_estrellas_victoria.enabled = False
    ent_estrellas_victoria.scale = 0
    menu_principal_ui.enabled = True
    menu_estrellas_ui.enabled = False
    menu_ayuda_ui.enabled = False
    juego_ui.enabled = False
    mundo_juego_2d.enabled = False

    actualizar_selector_menu()
    actualizar_musica_fondo()


def mostrar_tus_estrellas():
    limpiar_tareas_demo()
    _actualizar_fondo_segun_modo(False)
    halo_seleccion.enabled = False
    victoria_ui.enabled = False
    ent_estrellas_victoria.enabled = False
    ent_estrellas_victoria.scale = 0
    menu_principal_ui.enabled = False
    menu_estrellas_ui.enabled = True
    menu_ayuda_ui.enabled = False
    juego_ui.enabled = False
    mundo_juego_2d.enabled = False

    actualizar_vista_estrellas()
    actualizar_musica_fondo()


def mostrar_como_jugar():
    limpiar_tareas_demo()
    _actualizar_fondo_segun_modo(False)
    halo_seleccion.enabled = False
    victoria_ui.enabled = False
    ent_estrellas_victoria.enabled = False
    ent_estrellas_victoria.scale = 0
    menu_principal_ui.enabled = False
    menu_estrellas_ui.enabled = False
    menu_ayuda_ui.enabled = True
    juego_ui.enabled = False
    mundo_juego_2d.enabled = False
    actualizar_musica_fondo()


def iniciar_partida():
    _actualizar_fondo_segun_modo(True)
    victoria_ui.enabled = False
    ent_estrellas_victoria.enabled = False
    ent_estrellas_victoria.scale = 0
    menu_principal_ui.enabled = False
    menu_estrellas_ui.enabled = False
    menu_ayuda_ui.enabled = False
    juego_ui.enabled = True
    mundo_juego_2d.enabled = True

    construir_nivel()
    actualizar_musica_fondo()


def avanzar_siguiente_nivel():
    global nivel_actual, indice_dificultad

    max_n = cantidad_niveles_dif[dificultades[indice_dificultad]]
    if nivel_actual < max_n:
        nivel_actual += 1
    else:
        nivel_actual = 1
        indice_dificultad = (indice_dificultad + 1) % len(dificultades)

    construir_nivel()


btn_iniciar.on_click = iniciar_partida
btn_estrellas.on_click = mostrar_tus_estrellas
btn_como_jugar.on_click = mostrar_como_jugar
btn_volver_estrellas.on_click = mostrar_menu_principal
btn_volver_ayuda.on_click = mostrar_menu_principal

btn_reloj_hud.on_click = alternar_modo_contrarreloj
boton_menu_juego.on_click = mostrar_menu_principal
boton_auto.on_click = iniciar_demo_resolucion
boton_reiniciar.on_click = construir_nivel
boton_reiniciar_victoria.on_click = construir_nivel
boton_siguiente.on_click = avanzar_siguiente_nivel


def obtener_torre_cercana(mx, radio_max=2.35):
    # Devuelve el índice de la torre más cercana a la coordenada X dada
    distancias = [abs(mx - px) for px in posiciones_x]
    idx_min = distancias.index(min(distancias))

    if distancias[idx_min] < radio_max:
        return idx_min

    return None


def input(key):
    # Gestiona selección por clic y arrastre de discos superiores con el mouse
    global disco_arrastrado, torre_origen_arrastre, disco_seleccionado_clic, torre_origen_clic
    global mouse_down_pos, hubo_arrastre, offset_x, offset_y, cronometro_activo

    actualizar_musica_fondo()

    if not mundo_juego_2d.enabled or juego_terminado or modo_auto_activo or juego_en_pausa:
        return

    mx, my = obtener_mouse_mundo()

    if key == "left mouse down":
        mouse_down_pos = (mx, my)
        hubo_arrastre = False

        if disco_seleccionado_clic is not None and torre_origen_clic is not None:
            idx_destino_clic = obtener_torre_cercana(mx, radio_max=2.1)
            if idx_destino_clic is not None and idx_destino_clic != torre_origen_clic:
                mov_ok = ejecutar_movimiento_logico(torre_origen_clic, idx_destino_clic)
                if not mov_ok:
                    y_orig = calcular_y_disco(len(torres[torre_origen_clic]) - 1)
                    disco_seleccionado_clic.target_pos = Vec3(
                        posiciones_x[torre_origen_clic],
                        y_orig,
                        0.1 - len(torres[torre_origen_clic]) * 0.01
                    )
                    reproducir_sonido("error")
                    mensaje.text = "¡Movimiento inválido! No pongas un disco grande sobre uno pequeño"
                    mensaje.color = BTN_ROJO
            else:
                y_orig = calcular_y_disco(len(torres[torre_origen_clic]) - 1)
                disco_seleccionado_clic.target_pos = Vec3(
                    posiciones_x[torre_origen_clic],
                    y_orig,
                    0.1 - len(torres[torre_origen_clic]) * 0.01
                )

            disco_seleccionado_clic = None
            torre_origen_clic = None
            halo_seleccion.enabled = False
            return

        for idx_t, t in enumerate(torres):
            if len(t) > 0:
                disco_sup = t[-1]
                mitad_w = disco_sup.ancho_propio / 2 + 0.25
                mitad_h = ALTO_DISCO / 2 + 0.18

                if abs(mx - disco_sup.x) <= mitad_w and abs(my - disco_sup.y) <= mitad_h:
                    disco_arrastrado = disco_sup
                    torre_origen_arrastre = idx_t
                    offset_x = disco_sup.x - mx
                    offset_y = disco_sup.y - my
                    disco_arrastrado.z = -0.5
                    reproducir_sonido("levantar")

                    if not cronometro_activo:
                        cronometro_activo = True
                    break

    elif key == "left mouse up" and disco_arrastrado is not None:
        dist_cursor = math.hypot(mx - mouse_down_pos[0], my - mouse_down_pos[1])
        idx_destino = obtener_torre_cercana(disco_arrastrado.x)

        if dist_cursor < 0.18 and (idx_destino is None or idx_destino == torre_origen_arrastre):
            disco_seleccionado_clic = disco_arrastrado
            torre_origen_clic = torre_origen_arrastre
            y_elevado = calcular_y_disco(len(torres[torre_origen_clic]) - 1) + 0.55
            disco_seleccionado_clic.target_pos = Vec3(posiciones_x[torre_origen_clic], y_elevado, -0.4)
            halo_seleccion.enabled = True
            halo_seleccion.scale_x = disco_seleccionado_clic.ancho_propio + 0.24
            halo_seleccion.scale_y = ALTO_DISCO + 0.10
            halo_seleccion.position = (posiciones_x[torre_origen_clic], y_elevado, -0.35)
            mensaje.text = f"Disco levantado de {etiquetas_torres[torre_origen_clic]} — haz clic en la torre destino"
            mensaje.color = ORO_VIVO
        else:
            movimiento_valido = False
            if idx_destino is not None and idx_destino != torre_origen_arrastre:
                torre_dest = torres[idx_destino]
                if len(torre_dest) == 0 or torre_dest[-1].valor > disco_arrastrado.valor:
                    movimiento_valido = True

            if movimiento_valido:
                ejecutar_movimiento_logico(torre_origen_arrastre, idx_destino)
            else:
                y_orig = calcular_y_disco(len(torres[torre_origen_arrastre]) - 1)
                disco_arrastrado.target_pos = Vec3(
                    posiciones_x[torre_origen_arrastre],
                    y_orig,
                    0.1 - len(torres[torre_origen_arrastre]) * 0.01
                )
                if idx_destino is not None and idx_destino != torre_origen_arrastre:
                    reproducir_sonido("error")
                    mensaje.text = "¡Movimiento inválido! No pongas un disco grande sobre uno pequeño"
                    mensaje.color = BTN_ROJO

        for g in hologramas_postes:
            g.enabled = False

        disco_arrastrado = None
        torre_origen_arrastre = None


def _actualizar_hologramas(disco_activo, x_ref, torre_origen):
    # Posiciona y colorea la guía visual del disco en la torre cercana al cursor
    idx_cercano = obtener_torre_cercana(x_ref)
    for i, g in enumerate(hologramas_postes):
        if i == idx_cercano:
            g.enabled = True
            g.scale_x = disco_activo.ancho_propio

            t_dest = torres[i]
            es_valido = (
                len(t_dest) == 0
                or t_dest[-1].valor > disco_activo.valor
                or i == torre_origen
            )

            y_ghost = calcular_y_disco(
                len(t_dest) - (1 if i == torre_origen else 0)
            )
            g.y = y_ghost
            g.color = (
                c_rgb(100, 240, 120, 130)
                if es_valido
                else c_rgb(245, 80, 80, 140)
            )
        else:
            g.enabled = False


# =====================================================================
# 11. BUCLE PRINCIPAL DE ANIMACIÓN FLUIDA
# =====================================================================

_ultimo_seg_crono = -1


def update():
    # Actualiza pétalos, cronómetro, arrastre/guías, interpolación de discos y partículas
    global tiempo, tiempo_restante, hubo_arrastre, _ultimo_seg_crono

    dt = min(time.dt, 0.05)
    t_now = time.time()

    for pet in petalos_sakura:
        pet.y -= pet.vel_y * dt
        pet.x += (pet.vel_x + math.sin(t_now * 1.8 + pet.fase) * 0.015) * dt
        pet.rotation_z += 35 * dt

        if pet.y < -0.52:
            pet.y = 0.52
            pet.x = random.uniform(-0.88, 0.88)

    if menu_estrellas_ui.enabled:
        pulso = 1.0 + math.sin(t_now * 3.2) * 0.04
        estrella_top_grande.scale = (pulso, pulso, 1)

    if not mundo_juego_2d.enabled:
        return

    if halo_seleccion.enabled and disco_seleccionado_clic is not None:
        pulso_h = 1.0 + math.sin(t_now * 6.0) * 0.04
        halo_seleccion.scale_x = (disco_seleccionado_clic.ancho_propio + 0.24) * pulso_h
        halo_seleccion.y = disco_seleccionado_clic.y

    if cronometro_activo and not juego_terminado and not modo_auto_activo and not juego_en_pausa:
        if modo_contrarreloj:
            tiempo_restante = max(0.0, tiempo_restante - dt)
            seg_int = int(math.ceil(tiempo_restante))
            if seg_int != _ultimo_seg_crono:
                _ultimo_seg_crono = seg_int
                _refrescar_texto_reloj()
            if tiempo_restante <= 0.0:
                _fallo_contrarreloj()
                return
        else:
            tiempo += dt
            seg_int = int(tiempo)
            if seg_int != _ultimo_seg_crono:
                _ultimo_seg_crono = seg_int
                _refrescar_texto_reloj()

    if disco_arrastrado is not None:
        mx, my = obtener_mouse_mundo()
        if math.hypot(mx - mouse_down_pos[0], my - mouse_down_pos[1]) >= 0.18:
            hubo_arrastre = True

        disco_arrastrado.x = mx + offset_x
        disco_arrastrado.y = my + offset_y
        _actualizar_hologramas(disco_arrastrado, disco_arrastrado.x, torre_origen_arrastre)
    elif disco_seleccionado_clic is not None and torre_origen_clic is not None:
        mx, _ = obtener_mouse_mundo()
        _actualizar_hologramas(disco_seleccionado_clic, mx, torre_origen_clic)
    else:
        for g in hologramas_postes:
            g.enabled = False

    factor_lerp = min(dt * 32.0, 1.0)
    for d in todos_discos:
        if d is not disco_arrastrado:
            d.x = lerp(d.x, d.target_pos.x, factor_lerp)
            d.y = lerp(d.y, d.target_pos.y, factor_lerp)
            d.z = d.target_pos.z

    for onda in ondas_choque[:]:
        onda.scale_x += dt * 5.2
        onda.scale_y += dt * 1.8
        onda.alpha -= dt * 2.4

        if onda.alpha <= 0.05:
            ondas_choque.remove(onda)
            destroy(onda)

    for p in particulas_efecto[:]:
        p.x += p.vx * dt
        p.y += p.vy * dt
        p.vy -= 5.2 * dt
        p.vida -= dt

        if p.vida <= 0:
            particulas_efecto.remove(p)
            destroy(p)


# Inicialización de datos guardados, UI y música de fondo
cargar_progreso()
actualizar_selector_menu()
actualizar_vista_estrellas()
_refrescar_botones_audio()
actualizar_musica_fondo()

app.run()