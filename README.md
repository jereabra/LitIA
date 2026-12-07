<p align="center">
  <img src="static/litia_banner.png" alt="LitIA Logo" width="460">
</p>

# LitIA — Diferenciación de Litos Ureterales Distales vs. Flebolitos Pélvicos

Prototipo web de soporte a la decisión clínica y conjunto de activos visuales/conceptuales desarrollados para el **Congreso I+I+I 2026 — Hackathon Biociencias**, enfocado en el desafío urológico de distinguir **litos ureterales distales** de **flebolitos pélvicos** en tomografías computadas sin contraste (NECT).

> **Aviso:** Este repositorio archiva un prototipo académico y demostrativo desarrollado en el marco de un hackathon. **No es un dispositivo médico certificado ni debe utilizarse para decisiones clínicas reales.**

---

## Contexto Clínico

En la guardia urológica, las calcificaciones pelvianas cercanas al trayecto del uréter distal representan un dilema diagnóstico frecuente: un **lito ureteral** requiere manejo activo para prevenir uropatía obstructiva o sepsis, mientras que un **flebolito** es una calcificación venosa benigna que no justifica intervenciones invasivas (como una ureteroscopía).

<p align="center">
  <img src="comparativa_urologica_completa.png" alt="Comparativa 3D frontal vs lateral de lito vs flebolito" width="880">
  <br>
  <em>Ilustración 3D comparativa: en vista frontal (izquierda) ambas calcificaciones aparentan alinearse con el uréter; al rotar a vista lateral (derecha) se distingue si la lesión es intraluminal (lito) o extraluminal (flebolito).</em>
</p>

<p align="center">
  <img src="metafora_trilogia_comparativa.png" alt="Trilogía metafórica de trayectoria ureteral" width="880">
  <br>
  <em>Trilogía visual del desafío de seguimiento ureteral: trayecto desvanecido sin contraste, trayecto atravesando el cálculo (lito) vs. trayecto independiente de la calcificación (flebolito).</em>
</p>

---

## Funcionalidades del Prototipo Web

La aplicación Flask (`app.py` + `templates/index.html`) ofrece un flujo en dos vistas pensado para consulta rápida y respaldo auditable:

1. **Vista de Diagnóstico Rápido (`/`)**
   - Visualización de corte tomográfico axial limpio con soporte para carga de imágenes **DICOM (`.dcm`/`.dicom`)**, **JPG** y **PNG**.
   - Extracción automática de características tomográficas: atenuación media y pico en Unidades Hounsfield (HU), índice de esfericidad/morfología, *rim sign* (halo tisular), signo de *comet-tail* y lucencia central.
   - Casillas rápidas de signos secundarios obstructivos (hidronefrosis ipsilateral, dilatación ureteral proximal y estrías en grasa periureteral) con recálculo inmediato.
   - Síntesis clínica sobria con orientación diagnóstica, conducta sugerida y criterios determinantes.
2. **Vista de Respaldo, Validación y Edición Clínica (`/validacion`)**
   - **Entrevista médica y síntomas** con cálculo dinámico del **STONE Score** (0–13 pts) y estratificación de riesgo.
   - **Sedimento urinario y laboratorio** (microhematuria, cristaluria, leucocituria, creatinina y medicación habitual).
   - **Hallazgos en TC** editables y sincronizados bidireccionalmente con la vista principal.
   - **Comparativa longitudinal PACS / HCE** (evaluación de lesión nueva vs. calcificación vascular crónica estable preexistente).
   - Formato apto para impresión (`Imprimir Respaldo Completo`).
3. **Casos Clínicos Precargados**
   - `Caso 1`: Cólico renal agudo típico (**Lito ureteral distal**).
   - `Caso 2`: Molestia pélvica atípica con antecedente estable en PACS (**Flebolito pélvico**).
   - `Caso 3`: Calcificación juxta-ureteral limítrofe sin estudios previos (**Presentación intermedia / dudosa**).

---

## Business Model Canvas

<p align="center">
  <img src="static/canvas_litia_presentation.png" alt="Business Model Canvas LitIA" width="880">
</p>

También disponible en formato vectorial editable en [`static/canvas_litia.svg`](static/canvas_litia.svg) y generado programáticamente con [`generate_canvas.py`](generate_canvas.py) / [`generate_canvas_svg.py`](generate_canvas_svg.py).

---

## Instalación y Uso

### Requisitos

- Python 3.10 o superior

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/jereabra/LitIA.git
cd LitIA

# 2. (Opcional) Crear y activar entorno virtual
python -m venv .venv
# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
# En Linux/macOS:
# source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python app.py
```

Luego abrir `http://localhost:5000` en el navegador (en Windows también puede ejecutarse directamente `run_app.bat`).

---

## Estructura del Repositorio

```text
LitIA/
├── app.py                                      # Backend Flask, análisis de TC, STONE Score y síntesis clínica
├── templates/
│   └── index.html                              # Interfaz web responsiva (Tailwind CSS + Lucide)
├── static/
│   ├── presets/                                # Cortes TC de los 3 casos clínicos precargados
│   ├── litia_*.png / .jpg                      # Identidad visual, banners e íconos de LitIA
│   ├── canvas_litia_presentation.png           # Business Model Canvas (PNG)
│   ├── canvas_litia_template.png               # Plantilla del Canvas (PNG)
│   └── canvas_litia.svg                        # Business Model Canvas vectorial (SVG)
├── uploads/                                    # Carpeta temporal para archivos subidos en tiempo de ejecución
├── run_app.bat                                 # Lanzador rápido para Windows
├── requirements.txt                            # Dependencias de Python
├── comparativa_urologica_completa.png          # Comparativa 3D frontal vs. lateral
├── vista_frontal_corregida.png                 # Render 3D vista frontal con ejes coordenados
├── vista_lateral_corregida.png                 # Render 3D vista lateral con ejes coordenados
├── metafora_trilogia_comparativa.png           # Tríptico visual de trayectorias ureterales
├── metafora_1_manguera_degrade.png             # Panel 1 de la trilogía metafórica
├── metafora_2_pasa_por_piedra.png              # Panel 2 de la trilogía metafórica
├── metafora_3_no_atraviesa.png                 # Panel 3 de la trilogía metafórica
├── generate_canvas.py / generate_canvas_svg.py # Generadores del Business Model Canvas
├── render_metaphor_trilogy.py                  # Renderizado de la trilogía metafórica
├── generate_metaphor_series.py                 # Serie auxiliar de metáforas visuales
├── package_metaphor_series.py                  # Empaquetado del tríptico comparativo
├── axis_drawer.py / apply_final_axes.py        # Dibujo y superposición de ejes 3D (X, Y, Z)
├── generate_renders.py / update_renderer_v2.py # Escenas WebGL/Three.js de referencia
├── capture_renders.py / capture_v2.py          # Captura headless con Selenium
├── finalize_images.py / restore_images.py      # Postprocesamiento de imágenes
├── render_view.html / three.min.js             # Escena HTML/Three.js para renders 3D
├── Problemática Urología Hackathon 2026.pptx.pdf # Presentación original del desafío
├── Litos1.pdf                                  # Bibliografía: De Perrot et al. (2019)
└── litos2.pdf                                  # Bibliografía: Jendeberg et al. (2020)
```

---

## Referencias Bibliográficas

- **De Perrot, T. et al. (2019).** *Differentiating kidney stones from phleboliths in unenhanced low-dose computed tomography using radiomics and machine learning.* European Radiology. (`Litos1.pdf`)
- **Jendeberg, J., Thunberg, P., & Lidén, M. (2020).** *Differentiation of distal ureteral stones and pelvic phleboliths using a convolutional neural network.* Urolithiasis. (`litos2.pdf`)
- **Moore, C. L. et al. (2014).** *Derivation and validation of a clinical prediction rule for uncomplicated ureteral stone — the STONE score.* BMJ.
