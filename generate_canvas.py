import os
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1920
HEIGHT = 1080

# Colors matching user request: #b0df12 + blanco, negro, gris claro
BG_COLOR = (5, 7, 10)           # Deep Pitch Black
CARD_BG = (13, 17, 23)          # Dark Charcoal / Graphite Card
HERO_BG = (15, 22, 13)          # Dark Obsidian with subtle Lime undertone
LIME = (176, 223, 18)           # #b0df12 (Primary Accent)
WHITE = (255, 255, 255)         # Pure White
LIGHT_GRAY = (226, 232, 240)    # #e2e8f0 (Gris Claro for text)
MUTED_GRAY = (148, 163, 184)    # #94a3b8 (Gris Secundario)
BORDER_GRAY = (100, 116, 139)   # #64748b (Gris Claro para Bordes)

# Fonts
FONT_TITLE_MAIN = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
FONT_SUBTITLE = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
FONT_TAG = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 14)
FONT_BLOCK_TITLE = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 18)
FONT_ITEM_TITLE = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 13)
FONT_ITEM_DESC = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 12)

def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines = []
    curr = ""
    for w in words:
        test = curr + (" " if curr else "") + w
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w:
            curr = test
        else:
            if curr:
                lines.append(curr)
            curr = w
    if curr:
        lines.append(curr)
    return lines

def draw_bullet_block(draw, item_title, item_desc, x, y, max_w, bullet_color, title_color=WHITE, desc_color=LIGHT_GRAY):
    # Bullet dot
    draw.ellipse([x, y + 4, x + 6, y + 10], fill=bullet_color)
    indent_x = x + 15
    avail_w = max_w - 18
    
    # Title
    t_lines = wrap_text(draw, item_title, FONT_ITEM_TITLE, avail_w)
    curr_y = y
    for line in t_lines:
        draw.text((indent_x, curr_y), line, font=FONT_ITEM_TITLE, fill=title_color)
        curr_y += 17
        
    # Description (if any)
    if item_desc:
        d_lines = wrap_text(draw, item_desc, FONT_ITEM_DESC, avail_w)
        for line in d_lines:
            draw.text((indent_x, curr_y), line, font=FONT_ITEM_DESC, fill=desc_color)
            curr_y += 15
            
    return curr_y + 8

def build_canvas(is_template=False):
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    # 1. Header
    draw.text((60, 30), "BUSINESS MODEL CANVAS", font=FONT_TITLE_MAIN, fill=WHITE)
    draw.text((545, 30), "Lit", font=FONT_TITLE_MAIN, fill=WHITE)
    draw.text((587, 30), "IA", font=FONT_TITLE_MAIN, fill=LIME)
    
    sub = "Diferenciación de Litos Ureterales Distales vs. Flebolitos Pélvicos con Inteligencia Artificial"
    draw.text((60, 72), sub, font=FONT_SUBTITLE, fill=MUTED_GRAY)
    
    # Right badge
    badge = "CONGRESO I+I+I 2026 | HACKATHON BIOCIENCIAS"
    bb = draw.textbbox((0, 0), badge, font=FONT_TAG)
    bw = bb[2] - bb[0] + 28
    bx = WIDTH - 60 - bw
    draw.rounded_rectangle([bx, 36, bx + bw, 70], radius=6, fill=(18, 25, 12), outline=LIME, width=1)
    draw.text((bx + 14, 43), badge, font=FONT_TAG, fill=LIME)
    
    # Grid Dimensions
    LEFT = 60
    TOP = 112
    TOTAL_W = WIDTH - 120   # 1800 px
    TOTAL_H = HEIGHT - TOP - 38 # 930 px
    GAP = 14
    
    H_TOP = 620
    H_BOT = TOTAL_H - H_TOP - GAP # 296 px
    COL_W = (TOTAL_W - 4 * GAP) / 5 # 348.8 px
    
    c0_x = LEFT
    c1_x = c0_x + COL_W + GAP
    c2_x = c1_x + COL_W + GAP
    c3_x = c2_x + COL_W + GAP
    c4_x = c3_x + COL_W + GAP
    
    split_h = int((H_TOP - GAP) / 2)
    
    BOT_W = (TOTAL_W - GAP) / 2
    bot_y = TOP + H_TOP + GAP
    
    blocks = [
        {
            "id": "asoc",
            "rect": (c0_x, TOP, c0_x + COL_W, TOP + H_TOP),
            "title": "Asociaciones Clave",
            "border": BORDER_GRAY,
            "border_w": 2,
            "title_color": LIGHT_GRAY,
            "bg": CARD_BG,
            "bullet_color": LIGHT_GRAY,
            "items": [
                ("Servicios de Urología y Radiología", "Hospital Italiano de Buenos Aires y centros de alta complejidad."),
                ("Fabricantes de Tomógrafos", "Alianzas técnicas con Siemens Healthineers, GE, Philips y Canon."),
                ("Integradores PACS / RIS", "Conectores nativos para visores DICOM hospitalarios existentes."),
                ("Sociedades Médicas Especializadas", "Validación y auspicio con SAU (Soc. Arg. de Urología), AUA y EAU."),
                ("Comités de Ética e I+D", "Protocolos de investigación con datasets tomográficos anonimizados."),
                ("Infraestructura Cloud Médica", "Servidores seguros compatibles con normativas HIPAA y GDPR.")
            ]
        },
        {
            "id": "act",
            "rect": (c1_x, TOP, c1_x + COL_W, TOP + split_h),
            "title": "Actividades Clave",
            "border": BORDER_GRAY,
            "border_w": 2,
            "title_color": LIGHT_GRAY,
            "bg": CARD_BG,
            "bullet_color": LIGHT_GRAY,
            "items": [
                ("Entrenamiento y Tuning de Modelos", "Segmentación de la vía urinaria, gradientes HU y signos de halo."),
                ("Integración DICOM / PACS", "Lectura automática en tiempo real de estudios de urgencia."),
                ("Validación Clínica Multicéntrica", "Ensayos retrospectivos y prospectivos de concordancia diagnóstica."),
                ("Regulación SaMD", "Certificación como software médico ante organismos sanitarios.")
            ]
        },
        {
            "id": "rec",
            "rect": (c1_x, TOP + split_h + GAP, c1_x + COL_W, TOP + H_TOP),
            "title": "Recursos Clave",
            "border": BORDER_GRAY,
            "border_w": 2,
            "title_color": LIGHT_GRAY,
            "bg": CARD_BG,
            "bullet_color": LIGHT_GRAY,
            "items": [
                ("Dataset Clínico Gold Standard", "Casos confirmados por ureteroscopía o expulsión espontánea."),
                ("Algoritmo Multimodal Propietario", "Combinación de radiómica avanzada y redes neuronales profundas."),
                ("Equipo Interdisciplinario", "Urólogos especialistas, radiólogos y bioinformáticos."),
                ("Infraestructura de Inferencia", "Clúster GPU optimizado para respuesta clínica sub-segundo.")
            ]
        },
        {
            "id": "prop",
            "rect": (c2_x, TOP, c2_x + COL_W, TOP + H_TOP),
            "title": "Propuesta de Valor",
            "border": LIME,
            "border_w": 3,
            "title_color": LIME,
            "bg": HERO_BG,
            "bullet_color": LIME,
            "items": [
                ("Diferenciación Inmediata (< 5 s)", "Diagnóstico automatizado de alta precisión entre lito distal y flebolito."),
                ("Cero Intervenciones Innecesarias", "Evita cirugías invasivas (ureteroscopías) en pacientes con calcificaciones vasculares benignas."),
                ("Seguridad del Paciente", "Previene falsos negativos que deriven en uropatía obstructiva grave o sepsis urinaria."),
                ("Ahorro Hospitalario", "Disminuye repetición de tomografías radiantes y acorta tiempos de espera en guardia."),
                ("Score Urológico Explicable", "Reporte auditable con probabilidad %, diámetro exacto, atenuación HU y rim sign.")
            ]
        },
        {
            "id": "rel",
            "rect": (c3_x, TOP, c3_x + COL_W, TOP + split_h),
            "title": "Relaciones con Clientes",
            "border": LIME,
            "border_w": 2,
            "title_color": LIME,
            "bg": CARD_BG,
            "bullet_color": LIME,
            "items": [
                ("Copiloto Clínico No Invasivo", "Segunda opinión automatizada que apoya el criterio médico."),
                ("Soporte Médico Especializado 24/7", "Canal de soporte urgente para guardias y emergencias."),
                ("Onboarding en 15 Minutos", "Capacitación intuitiva sin fricción para el personal médico."),
                ("Colaboración Académica", "Publicaciones científicas conjuntas y validación con los centros.")
            ]
        },
        {
            "id": "can",
            "rect": (c3_x, TOP + split_h + GAP, c3_x + COL_W, TOP + H_TOP),
            "title": "Canales",
            "border": LIME,
            "border_w": 2,
            "title_color": LIME,
            "bg": CARD_BG,
            "bullet_color": LIME,
            "items": [
                ("Integración PACS / RIS Hospitalario", "Visualización directa del score en la estación de informe médico."),
                ("Plataforma Web SaaS Segura", "Acceso en la nube para interconsultas remotas y segunda opinión."),
                ("Congresos y Jornadas Médicas", "Presentaciones y demostraciones clínicas (SAU, EAU, I+I+I)."),
                ("Venta Institucional B2B", "Contratación directa con Direcciones Médicas y Gerencias.")
            ]
        },
        {
            "id": "seg",
            "rect": (c4_x, TOP, c4_x + COL_W, TOP + H_TOP),
            "title": "Segmento de Clientes",
            "border": LIME,
            "border_w": 2,
            "title_color": LIME,
            "bg": CARD_BG,
            "bullet_color": LIME,
            "items": [
                ("Hospitales y Sanatorios Privados", "Instituciones con alta demanda de guardias tomográficas."),
                ("Servicios de Diagnóstico por Imágenes", "Centros radiológicos que buscan estandarizar informes pélvicos."),
                ("Médicos de Urgencias y Residentes", "Soporte de alta confianza en guardias nocturnas críticas."),
                ("Urólogos Quirúrgicos", "Confirmación prequirúrgica objetiva antes de instrumentar vía."),
                ("Empresas de Teleradiología", "Redes de telediagnóstico que procesan alto volumen a distancia.")
            ]
        },
        {
            "id": "cost",
            "rect": (LEFT, bot_y, LEFT + BOT_W, bot_y + H_BOT),
            "title": "Estructura de Costos",
            "border": WHITE,
            "border_w": 2,
            "title_color": WHITE,
            "bg": CARD_BG,
            "bullet_color": WHITE,
            "is_bottom": True,
            "items": [
                ("I+D e Inteligencia Artificial", "Investigación continua en radiómica, visión 3D y modelos neuronales."),
                ("Infraestructura Cloud Médica", "Servidores GPU de baja latencia con almacenamiento cifrado HIPAA."),
                ("Certificaciones y Normativas SaMD", "Costos de homologación sanitaria, ensayos clínicos y auditorías."),
                ("Curaduría y Etiquetado de Datos", "Compensación a especialistas para etiquetado y control de sesgos."),
                ("Operaciones y Despliegue B2B", "Integración técnica con sistemas hospitalarios y soporte 24/7.")
            ]
        },
        {
            "id": "ingr",
            "rect": (LEFT + BOT_W + GAP, bot_y, LEFT + TOTAL_W, bot_y + H_BOT),
            "title": "Fuentes de Ingresos",
            "border": LIME,
            "border_w": 2,
            "title_color": LIME,
            "bg": CARD_BG,
            "bullet_color": LIME,
            "is_bottom": True,
            "items": [
                ("Suscripción SaaS Hospitalaria (B2B)", "Tarifa plana anual recurrente por servicio de urgencias o imágenes."),
                ("Modelo Pay-Per-Scan", "Cobro por estudio procesado para clínicas medianas y teleradiología."),
                ("Licencias Enterprise On-Premise", "Implementación en servidores locales para redes de salud de alta seguridad."),
                ("Módulo de Auditoría y Reportes de Impacto", "Servicio premium de analítica institucional sobre reducción de costos y errores.")
            ]
        }
    ]
    
    for b in blocks:
        r = b["rect"]
        # Card body
        draw.rounded_rectangle(r, radius=12, fill=b["bg"], outline=b["border"], width=b["border_w"])
        
        # Header title
        pad_x = 18
        pad_y = 15
        draw.text((r[0] + pad_x, r[1] + pad_y), b["title"], font=FONT_BLOCK_TITLE, fill=b["title_color"])
        
        if not is_template:
            body_y = r[1] + pad_y + 32
            max_w = (r[2] - r[0]) - (pad_x * 2)
            
            if b.get("is_bottom"):
                sub_w = (max_w - 24) / 2
                half = (len(b["items"]) + 1) // 2
                col1 = b["items"][:half]
                col2 = b["items"][half:]
                
                # Column 1
                curr_y = body_y
                for t, d in col1:
                    curr_y = draw_bullet_block(draw, t, d, r[0] + pad_x, curr_y, sub_w, b["bullet_color"], title_color=WHITE, desc_color=LIGHT_GRAY)
                    
                # Column 2
                curr_y = body_y
                for t, d in col2:
                    curr_y = draw_bullet_block(draw, t, d, r[0] + pad_x + sub_w + 24, curr_y, sub_w, b["bullet_color"], title_color=WHITE, desc_color=LIGHT_GRAY)
            else:
                curr_y = body_y
                for t, d in b["items"]:
                    curr_y = draw_bullet_block(draw, t, d, r[0] + pad_x, curr_y, max_w, b["bullet_color"], title_color=WHITE, desc_color=LIGHT_GRAY)
                    
    name = "canvas_litia_presentation.png" if not is_template else "canvas_litia_template.png"
    out_path = os.path.join("static", name)
    img.save(out_path, quality=95)
    print("Exported:", out_path)
    return out_path

build_canvas(is_template=False)
build_canvas(is_template=True)
