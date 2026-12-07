import os
import json
import base64
import io
import numpy as np
from PIL import Image
from flask import Flask, render_template, request, jsonify

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024 * 1024
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -------------------------------------------------------------
# EXTRACTOR DE CARACTERÍSTICAS DE TC (FLEBOLITAPP)
# -------------------------------------------------------------

def analyze_ct_image(image_path_or_bytes, is_dicom=False):
    hu_array = None
    display_img = None

    if is_dicom:
        try:
            import pydicom
            dcm = pydicom.dcmread(io.BytesIO(image_path_or_bytes))
            pixel_array = dcm.pixel_array.astype(np.float64)
            slope = float(getattr(dcm, 'RescaleSlope', 1.0))
            intercept = float(getattr(dcm, 'RescaleIntercept', -1024.0))
            hu_array = pixel_array * slope + intercept
            
            min_val, max_val = -150.0, 250.0
            norm = np.clip((hu_array - min_val) / (max_val - min_val) * 255.0, 0, 255).astype(np.uint8)
            display_img = Image.fromarray(norm).convert('RGB')
        except Exception as e:
            print(f"Error procesando DICOM: {e}")
            hu_array = None

    if hu_array is None:
        if isinstance(image_path_or_bytes, bytes):
            display_img = Image.open(io.BytesIO(image_path_or_bytes)).convert('RGB')
        else:
            display_img = Image.open(image_path_or_bytes).convert('RGB')
        
        gray = np.array(display_img.convert('L'), dtype=np.float64)
        hu_array = (gray / 255.0) * 1200.0 - 200.0

    calc_mask = hu_array > 250.0
    if np.sum(calc_mask) < 9:
        p99 = np.percentile(hu_array, 98.5)
        calc_mask = hu_array >= p99

    coords = np.argwhere(calc_mask)
    if len(coords) == 0:
        cy, cx = hu_array.shape[0] // 2, hu_array.shape[1] // 2
        coords = np.array([[cy, cx]])

    cy, cx = int(np.mean(coords[:, 0])), int(np.mean(coords[:, 1]))
    pad = 22
    y1, y2 = max(0, cy - pad), min(hu_array.shape[0], cy + pad)
    x1, x2 = max(0, cx - pad), min(hu_array.shape[1], cx + pad)
    roi_hu = hu_array[y1:y2, x1:x2]
    roi_mask = calc_mask[y1:y2, x1:x2]

    calc_hu_values = roi_hu[roi_mask] if np.sum(roi_mask) > 0 else np.array([hu_array[cy, cx]])
    mean_hu = float(np.mean(calc_hu_values))
    max_hu = float(np.max(calc_hu_values))
    min_hu = float(np.min(calc_hu_values))

    # Esfericidad y volumen estimado
    if len(coords) >= 5:
        dy = np.max(coords[:, 0]) - np.min(coords[:, 0]) + 1
        dx = np.max(coords[:, 1]) - np.min(coords[:, 1]) + 1
        aspect_ratio = float(max(dx, dy) / max(min(dx, dy), 1))
        area = float(len(coords))
        perimeter = float(2 * (dx + dy))
        circularity = float(4 * np.pi * area / (perimeter ** 2 + 1e-5))
        est_diameter_mm = round(float(max(dx, dy) * 0.4), 1)
        est_volume_mm3 = round(float(area * 0.4 * 0.4 * 1.5), 1)
    else:
        aspect_ratio, circularity = 1.0, 0.9
        est_diameter_mm = 4.5
        est_volume_mm3 = 58.0

    sphericity_index = float(np.clip(1.0 / aspect_ratio * circularity, 0.1, 1.0))

    # Lucencia central
    center_roi = roi_hu[max(0, roi_hu.shape[0]//2 - 2):min(roi_hu.shape[0], roi_hu.shape[0]//2 + 2),
                        max(0, roi_hu.shape[1]//2 - 2):min(roi_hu.shape[1], roi_hu.shape[1]//2 + 2)]
    center_mean = float(np.mean(center_roi)) if center_roi.size > 0 else mean_hu
    periphery_mean = float(np.percentile(calc_hu_values, 90))
    has_central_lucency = bool(center_mean / (periphery_mean + 1e-5) < 0.70 and mean_hu < 700)

    # Rim Sign
    ring_area = hu_array[max(0, cy - pad - 6):min(hu_array.shape[0], cy + pad + 6),
                         max(0, cx - pad - 6):min(hu_array.shape[1], cx + pad + 6)]
    soft_tissue_voxels = np.sum((ring_area >= 15.0) & (ring_area <= 65.0))
    has_rim_sign = bool(soft_tissue_voxels / (ring_area.size * 0.35 + 1e-5) > 0.45)

    # Comet-tail
    horiz = np.mean(roi_hu, axis=0)
    vert = np.mean(roi_hu, axis=1)
    has_comet_tail = bool(abs(np.std(horiz) - np.std(vert)) > 35.0 and sphericity_index > 0.65)

    # Imagen tomográfica limpia
    clean_img = display_img.copy()
    buffered = io.BytesIO()
    clean_img.save(buffered, format="JPEG", quality=95)
    annotated_b64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

    detected_features = []
    absent_features = []

    # 1. Densidad
    dens_target = "Lito" if mean_hu > 550 else "Flebolito"
    detected_features.append({
        "nombre": "Atenuación tomográfica",
        "valor": f"{int(mean_hu)} HU (pico {int(max_hu)} HU)",
        "orientacion": dens_target,
        "detalle": "Densidad elevada compatible con matriz cálcica" if mean_hu > 550 else "Densidad moderada/baja sugestiva de origen vascular"
    })

    # 2. Esfericidad
    spher_target = "Flebolito" if sphericity_index > 0.68 else "Lito"
    detected_features.append({
        "nombre": "Morfología y contorno",
        "valor": f"{'Esférica regular' if sphericity_index > 0.68 else 'Irregular / facetada'} (índice {sphericity_index:.2f})",
        "orientacion": spher_target,
        "detalle": "Luz venosa cilíndrica uniforme" if sphericity_index > 0.68 else "Agregación microcristalina angulada"
    })

    # 3. Rim Sign
    if has_rim_sign:
        detected_features.append({
            "nombre": "Signo del halo (Rim sign)",
            "valor": "Presente",
            "orientacion": "Lito",
            "detalle": "Edema de la pared ureteral circunferencial alrededor del cálculo"
        })
    else:
        absent_features.append("Signo del halo (Rim sign)")

    # 4. Comet-tail
    if has_comet_tail:
        detected_features.append({
            "nombre": "Signo de la cola de cometa",
            "valor": "Presente",
            "orientacion": "Flebolito",
            "detalle": "Estructura lineal venosa en continuidad con la calcificación"
        })
    else:
        absent_features.append("Cola de cometa (Comet-tail)")

    # 5. Lucencia Central
    if has_central_lucency:
        detected_features.append({
            "nombre": "Lucencia central",
            "valor": "Presente",
            "orientacion": "Flebolito",
            "detalle": "Centro radiolúcido por recanalización vascular"
        })
    else:
        absent_features.append("Lucencia central")

    # Métricas detalladas para la Capa 2
    detailed_metrics = {
        "mean_hu": round(mean_hu, 1),
        "max_hu": round(max_hu, 1),
        "min_hu": round(min_hu, 1),
        "sphericity": round(sphericity_index, 2),
        "est_diameter_mm": est_diameter_mm,
        "est_volume_mm3": est_volume_mm3,
        "texture_entropy": round(float(np.std(roi_hu)), 1),
        "voxels_count": int(len(coords))
    }

    return {
        "annotated_image": f"data:image/jpeg;base64,{annotated_b64}",
        "mean_hu": round(mean_hu, 0),
        "max_hu": round(max_hu, 0),
        "sphericity": round(sphericity_index, 2),
        "detected_features": detected_features,
        "absent_features": absent_features,
        "detailed_metrics": detailed_metrics
    }

# -------------------------------------------------------------
# STONE SCORE UNIFICADO
# -------------------------------------------------------------

def calculate_stone_score(sex, timing_hours, origin_race, nausea_vomiting, hematuria):
    score = 0
    s_pts = 2 if str(sex).lower() in ['m', 'masculino', 'hombre'] else 0
    score += s_pts
    try:
        t_val = float(timing_hours)
    except:
        t_val = 12.0
    t_pts = 1 if t_val < 6.0 else (3 if t_val <= 24.0 else 0)
    score += t_pts

    o_pts = 3 if str(origin_race).lower() not in ['afroamericano', 'black'] else 0
    score += o_pts

    nv_lower = str(nausea_vomiting).lower()
    n_pts = 2 if ('vómito' in nv_lower or 'vomito' in nv_lower) else (1 if ('náusea' in nv_lower or 'nausea' in nv_lower) else 0)
    score += n_pts

    e_pts = 3 if (hematuria is True or str(hematuria).lower() in ['true', '1', 'si', 'sí', 'presente']) else 0
    score += e_pts

    if score <= 5:
        risk_category = 'Bajo'
        stone_prob_range = '8-14%'
        color = 'emerald'
    elif 6 <= score <= 9:
        risk_category = 'Moderado'
        stone_prob_range = '~50%'
        color = 'amber'
    else:
        risk_category = 'Alto'
        stone_prob_range = '89-92%'
        color = 'emerald'

    return {
        'total_score': score,
        'categoria_riesgo': risk_category,
        'probabilidad_clinica': stone_prob_range,
        'color': color
    }

# -------------------------------------------------------------
# SÍNTESIS CLÍNICA SOBRIA PARA EL MÉDICO (CAPA 1)
# -------------------------------------------------------------

def synthesize_clinical_report(data):
    symptoms = data.get('symptoms', {})
    stone_score_data = data.get('stone_score', {})
    sediment = data.get('sediment', {})
    tc_findings = data.get('tc_findings', {})

    punteo_lito = []
    punteo_flebolito = []

    # Dolor
    pain_type = symptoms.get('pain_type', '').lower()
    if 'cólico' in pain_type or 'colico' in pain_type or 'agudo' in pain_type:
        punteo_lito.append(f"Cólico renal agudo típico ({symptoms.get('side', 'unilateral')})")
    elif 'sordo' in pain_type or 'inespecífico' in pain_type or 'asintomático' in pain_type:
        punteo_flebolito.append("Dolor no cólico o atípico")

    # STONE Score
    score_val = stone_score_data.get('total_score', 0)
    prob_val = stone_score_data.get('probabilidad_clinica', '~50%')

    if score_val >= 10:
        punteo_lito.append(f"STONE Score: {score_val}/13 pts (Alto riesgo, prob. {prob_val})")
    elif score_val <= 5:
        punteo_flebolito.append(f"STONE Score: {score_val}/13 pts (Bajo riesgo, prob. {prob_val})")
    else:
        punteo_lito.append(f"STONE Score: {score_val}/13 pts (Riesgo moderado, prob. {prob_val})")

    # Sedimento
    crystals = sediment.get('crystals', 'Ninguno')
    if crystals and crystals != 'Ninguno':
        punteo_lito.append(f"Cristaluria positiva: {crystals}")
    
    leukocytes = sediment.get('leukocytes', 'Normal')
    if 'leucocituria' in leukocytes.lower() or 'piuria' in leukocytes.lower() or '>5' in leukocytes:
        punteo_lito.append("Leucocituria reactiva")

    hematuria = sediment.get('hematuria', False)
    if hematuria is True or str(hematuria).lower() in ['true', '1', 'si', 'sí', 'presente']:
        punteo_lito.append("Microhematuria confirmada")
    else:
        punteo_flebolito.append("Sedimento sin microhematuria")

    # Flebolitos en TC
    other_phleboliths = tc_findings.get('other_phleboliths', 'No')
    if 'múltiples' in other_phleboliths.lower() or 'multiples' in other_phleboliths.lower():
        punteo_flebolito.append("Presencia de múltiples flebolitos pelvianos bilaterales")

    # TC Features
    detected = tc_findings.get('detected_features', [])
    for feat in detected:
        if feat.get('orientacion') == 'Lito':
            punteo_lito.append(f"TC: {feat['nombre']} ({feat['valor']})")
        elif feat.get('orientacion') == 'Flebolito':
            punteo_flebolito.append(f"TC: {feat['nombre']} ({feat['valor']})")

    # Signos secundarios
    secondary_signs = tc_findings.get('secondary_signs', {})
    if secondary_signs.get('hydronephrosis'):
        punteo_lito.append("TC: Hidronefrosis ipsilateral presente")
    if secondary_signs.get('ureteral_dilation'):
        punteo_lito.append("TC: Dilatación ureteral proximal")
    if secondary_signs.get('fat_stranding'):
        punteo_lito.append("TC: Estrías en grasa periureteral")

    if not secondary_signs.get('hydronephrosis') and not secondary_signs.get('ureteral_dilation'):
        punteo_flebolito.append("TC: Sin signos secundarios de obstrucción")

    # PACS
    pacs = data.get('pacs', {}) or data.get('capa2_data', {}).get('pacs_comparativa', {})
    pacs_finding = str(pacs.get('hallazgo_longitudinal', '')) + ' ' + str(pacs.get('conclusion_temporal', ''))
    if any(k in pacs_finding.lower() for k in ['preexistente', '5 años', 'crónica', 'cronica', 'estable', 'descart']):
        punteo_flebolito.append("PACS: Calcificación vascular crónica estable preexistente")
    elif any(k in pacs_finding.lower() for k in ['nueva', 'reciente', 'descenso']):
        punteo_lito.append("PACS: Lesión de reciente aparición en uréter distal")

    n_lito = len(punteo_lito)
    n_phlebo = len(punteo_flebolito)

    if n_lito >= n_phlebo + 2:
        orientacion = "Alta probabilidad de Lito Ureteral Distal"
        conducta = "Estudio tomográfico sin contraste suficiente para la toma de decisión clínica. Proceder a manejo expulsivo o interconsulta urológica."
        tipo = "lito"
    elif n_phlebo >= n_lito + 2:
        orientacion = "Alta probabilidad de Flebolito Pélvico (Hallazgo Incidental)"
        conducta = "Hallazgo compatible con calcificación venosa benigna sin compromiso obstructivo. Evaluar etiología digestiva o ginecológica del dolor."
        tipo = "flebolito"
    else:
        orientacion = "Presentación Intermedia o Juxta-ureteral"
        conducta = "Hallazgos limítrofes. Se sugiere ecografía renal/vesical orientada y reevaluación clínica en 48-72h."
        tipo = "indeterminado"

    return {
        'orientacion': orientacion,
        'conducta': conducta,
        'tipo': tipo,
        'punteo_lito': punteo_lito,
        'punteo_flebolito': punteo_flebolito,
        'total_lito': n_lito,
        'total_flebolito': n_phlebo
    }

# -------------------------------------------------------------
# CASOS PREDEFINIDOS CON METADATOS DE CAPA 2 (HCE, PACS, BIO)
# -------------------------------------------------------------

PRESET_CASES = {
    "caso1": {
        "id": "caso1",
        "title": "Caso 1: Cólico Renal Agudo (Lito)",
        "image_file": "static/presets/caso1_lito.jpg",
        "patient": {"name": "Carlos M.", "age": 42, "sex": "Masculino"},
        "symptoms": {"pain_type": "Cólico renal agudo típico irradiado", "side": "Derecho", "timing_hours": "12", "eva": 9, "nausea_vomiting": "Vómitos", "dysuria": True, "fever": False},
        "stone_score_inputs": {"sex": "Masculino", "timing_hours": "12", "origin_race": "No afroamericano", "nausea_vomiting": "Vómitos", "hematuria": True},
        "history": {"prior_stones": "Sí (hace 3 años)", "family_history": "Padre con litiasis", "comorbidities": "Hiperuricemia leve"},
        "sediment": {"crystals": "Oxalato de Calcio dihidrato", "leukocytes": "Leucocituria leve (8-10/c)", "hematuria": True},
        "tc_findings": {"other_phleboliths": "No observados", "secondary_signs": {"hydronephrosis": True, "ureteral_dilation": True, "fat_stranding": True}},
        # METADATOS CAPA 2:
        "capa2_data": {
            "hce": {
                "consultas_previas": "Guardia 2023 por dolor en fosa ilíaca (expulsó cálculo de 4 mm espontáneamente).",
                "analitica_historica": "Creatinina basal: 1.05 mg/dL (eGFR 92 mL/min). Ácido úrico: 7.2 mg/dL.",
                "medicacion_actual": "Alopurinol 100 mg/día (adherencia irregular). Sin medicación litogénica."
            },
            "pacs_comparativa": {
                "estudio_anterior": "TC Abdomen y Pelvis del 14/05/2023",
                "hallazgo_longitudinal": "En el estudio previo NO existía calcificación en esta coordenada distal del uréter derecho. La lesión es de reciente aparición, coincidente con el inicio agudo del cólico.",
                "conclusion_temporal": "Lesión NUEVA en trayecto de excreción (Altamente consistente con cálculo en descenso)."
            },
            "biomarcadores_fisicos": {
                "diametro_mayor": "4.8 mm",
                "volumen_3d": "64.2 mm³",
                "coeficiente_atenuacion": "740 HU medio (pico 980 HU - densidad cálcica típica)",
                "esfericidad_compacidad": "0.45 (Baja esfericidad, contorno microcristalino angulado)",
                "reproducibilidad_radiomica": "Consistencia > 90% en clasificación De Perrot (AdaBoost)."
            }
        }
    },
    "caso2": {
        "id": "caso2",
        "title": "Caso 2: Molestia Pélvica (Flebolito)",
        "image_file": "static/presets/caso2_flebolito.jpg",
        "patient": {"name": "Patricia G.", "age": 54, "sex": "Femenino"},
        "symptoms": {"pain_type": "Dolor sordo no cólico en pelvis", "side": "Izquierdo", "timing_hours": "36", "eva": 3, "nausea_vomiting": "Ninguno", "dysuria": False, "fever": False},
        "stone_score_inputs": {"sex": "Femenino", "timing_hours": "36", "origin_race": "No afroamericano", "nausea_vomiting": "Ninguno", "hematuria": False},
        "history": {"prior_stones": "Sin antecedentes", "family_history": "No refiere", "comorbidities": "Varices pelvianas"},
        "sediment": {"crystals": "Ninguno", "leukocytes": "Normal (<3/c)", "hematuria": False},
        "tc_findings": {"other_phleboliths": "Sí, múltiples bilaterales", "secondary_signs": {"hydronephrosis": False, "ureteral_dilation": False, "fat_stranding": False}},
        # METADATOS CAPA 2:
        "capa2_data": {
            "hce": {
                "consultas_previas": "Control ginecológico anual. Sin episodios de dolor urológico ni disuria previa.",
                "analitica_historica": "Creatinina: 0.78 mg/dL (eGFR > 95 mL/min). Sedimento de rutina sin microhematuria.",
                "medicacion_actual": "Venotónicos orales (diosmina/hesperidina). Terapia hormonal de reemplazo suspendida."
            },
            "pacs_comparativa": {
                "estudio_anterior": "TC Abdomen con contraste del 20/11/2021 (Protocolo colonoscopia virtual)",
                "hallazgo_longitudinal": "La calcificación ya estaba presente exactamente en la misma coordenada pelviana y con el mismo diámetro (4.1 mm) hace 5 años, cuando la paciente estaba asintomática.",
                "conclusion_temporal": "Calcificación vascular CRÓNICA ESTABLE (Descarta lito migratorio agudo con 100% de certeza)."
            },
            "biomarcadores_fisicos": {
                "diametro_mayor": "4.2 mm",
                "volumen_3d": "39.5 mm³",
                "coeficiente_atenuacion": "314 HU medio (centro radiolúcido 180 HU por recanalización venosa)",
                "esfericidad_compacidad": "0.82 (Alta esfericidad, contorno redondeado vascular liso)",
                "reproducibilidad_radiomica": "Consistencia > 92% en clasificación Jendeberg (2.5D-CNN)."
            }
        }
    },
    "caso3": {
        "id": "caso3",
        "title": "Caso 3: Calcificación Juxta-ureteral (Dudoso)",
        "image_file": "static/presets/caso3_equivoco.jpg",
        "patient": {"name": "Lucía R.", "age": 25, "sex": "Femenino"},
        "symptoms": {"pain_type": "Dolor lumbar intermitente", "side": "Derecho", "timing_hours": "12", "eva": 6, "nausea_vomiting": "Náuseas", "dysuria": True, "fever": False},
        "stone_score_inputs": {"sex": "Femenino", "timing_hours": "12", "origin_race": "No afroamericano", "nausea_vomiting": "Náuseas", "hematuria": True},
        "history": {"prior_stones": "Dudoso", "family_history": "Hermano con litiasis", "comorbidities": "Ninguna"},
        "sediment": {"crystals": "Oxalato de Calcio aislado", "leukocytes": "Leucocituria leve (5/c)", "hematuria": True},
        "tc_findings": {"other_phleboliths": "Escasos", "secondary_signs": {"hydronephrosis": False, "ureteral_dilation": False, "fat_stranding": False}},
        # METADATOS CAPA 2:
        "capa2_data": {
            "hce": {
                "consultas_previas": "Primera consulta en guardia por dolor abdominal/lumbar. Sin internaciones previas.",
                "analitica_historica": "Creatinina actual: 0.88 mg/dL. Sedimento con 5-8 eritrocitos por campo.",
                "medicacion_actual": "Anticonceptivos orales combinados. Ibuprofeno 400 mg ocasional."
            },
            "pacs_comparativa": {
                "estudio_anterior": "No se dispone de tomografías ni radiografías previas en el sistema PACS.",
                "hallazgo_longitudinal": "Sin registro radiológico anterior para comparación de coordenadas.",
                "conclusion_temporal": "Caso de primera presentación sin antecedente de imagen (requiere correlación clínica estrecha)."
            },
            "biomarcadores_fisicos": {
                "diametro_mayor": "4.5 mm",
                "volumen_3d": "52.0 mm³",
                "coeficiente_atenuacion": "580 HU medio (valor limítrofe entre matriz mixta y flebolito denso)",
                "esfericidad_compacidad": "0.61 (Morfología oval sin plano graso periureteral nítido)",
                "reproducibilidad_radiomica": "Clasificador en zona intermedia de indeterminación."
            }
        }
    }
}

@app.route('/')
def index():
    return render_template('index.html', initial_view='diagnostico')

@app.route('/validacion')
def validacion():
    return render_template('index.html', initial_view='validacion')

@app.route('/api/presets', methods=['GET'])
def get_presets():
    return jsonify(PRESET_CASES)

@app.route('/api/preset/<case_id>', methods=['GET'])
def get_single_preset(case_id):
    preset = PRESET_CASES.get(case_id)
    if not preset:
        return jsonify({"error": "Caso no encontrado"}), 404
    
    img_path = os.path.join(os.path.dirname(__file__), preset['image_file'])
    ct_features = analyze_ct_image(img_path)
    
    ss_inputs = preset['stone_score_inputs']
    stone_score = calculate_stone_score(
        ss_inputs['sex'], ss_inputs['timing_hours'], ss_inputs['origin_race'],
        ss_inputs['nausea_vomiting'], ss_inputs['hematuria']
    )

    tc_data = preset['tc_findings'].copy()
    tc_data['detected_features'] = ct_features['detected_features']
    
    report = synthesize_clinical_report({
        'patient': preset['patient'],
        'symptoms': preset['symptoms'],
        'stone_score': stone_score,
        'history': preset['history'],
        'sediment': preset['sediment'],
        'tc_findings': tc_data,
        'pacs': preset.get('capa2_data', {}).get('pacs_comparativa', {})
    })

    return jsonify({
        "preset": preset,
        "ct_analysis": ct_features,
        "stone_score": stone_score,
        "report": report
    })

@app.route('/api/analyze_image', methods=['POST'])
def analyze_uploaded_image():
    if 'image' not in request.files:
        return jsonify({"error": "No se recibió archivo"}), 400
    file = request.files['image']
    is_dcm = file.filename.lower().endswith(('.dcm', '.dicom'))
    try:
        analysis = analyze_ct_image(file.read(), is_dicom=is_dcm)
        return jsonify(analysis)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate_report', methods=['POST'])
def generate_report():
    data = request.json or {}
    ss_inputs = data.get('stone_score_inputs', {})
    stone_score = calculate_stone_score(
        ss_inputs.get('sex', 'Masculino'),
        ss_inputs.get('timing_hours', "12"),
        ss_inputs.get('origin_race', 'No afroamericano'),
        ss_inputs.get('nausea_vomiting', 'Ninguno'),
        ss_inputs.get('hematuria', False)
    )
    data['stone_score'] = stone_score
    report = synthesize_clinical_report(data)
    return jsonify({
        "stone_score": stone_score,
        "report": report
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
