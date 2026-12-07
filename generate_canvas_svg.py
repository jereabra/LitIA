import os

SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="100%" height="100%" style="background-color: #05070a; font-family: 'Segoe UI', Inter, -apple-system, sans-serif;">
  <defs>
    <linearGradient id="heroGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#141d11" />
      <stop offset="100%" stop-color="#0e141a" />
    </linearGradient>
    <filter id="glowLime" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="8" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- Header -->
  <text x="60" y="58" fill="#ffffff" font-size="32" font-weight="800" letter-spacing="-0.5">BUSINESS MODEL CANVAS</text>
  <text x="515" y="58" fill="#ffffff" font-size="32" font-weight="800">Lit</text>
  <text x="555" y="58" fill="#b0df12" font-size="32" font-weight="900">IA</text>
  <text x="60" y="88" fill="#94a3b8" font-size="16" font-weight="400">Diferenciación de Litos Ureterales Distales vs. Flebolitos Pélvicos con Inteligencia Artificial</text>

  <!-- Tag Pill -->
  <rect x="1440" y="34" width="420" height="38" rx="6" fill="#141c0e" stroke="#b0df12" stroke-width="1.5" />
  <text x="1650" y="58" fill="#b0df12" font-size="13" font-weight="700" text-anchor="middle" letter-spacing="0.5">CONGRESO I+I+I 2026 | HACKATHON BIOCIENCIAS</text>

  <!-- GRID DEFINITIONS -->
  <!-- 1. Asociaciones Clave -->
  <rect x="60" y="112" width="348" height="620" rx="12" fill="#0d1117" stroke="#64748b" stroke-width="2" />
  <text x="80" y="142" fill="#cbd5e1" font-size="18" font-weight="700">Asociaciones Clave</text>
  <g transform="translate(80, 172)" fill="#cbd5e1" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#cbd5e1" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Servicios de Urología y Radiología</text>
    <text x="16" y="24" fill="#94a3b8">Hosp. Italiano y centros de alta complejidad.</text>

    <circle cx="4" cy="47" r="3" fill="#cbd5e1" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Fabricantes de Tomógrafos</text>
    <text x="16" y="66" fill="#94a3b8">Siemens, GE Healthcare, Philips, Canon.</text>

    <circle cx="4" cy="89" r="3" fill="#cbd5e1" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Integradores PACS / RIS</text>
    <text x="16" y="108" fill="#94a3b8">Conexión nativa con visores DICOM de guardia.</text>

    <circle cx="4" cy="131" r="3" fill="#cbd5e1" />
    <text x="16" y="134" fill="#ffffff" font-weight="700" font-size="13">Sociedades Médicas Especializadas</text>
    <text x="16" y="150" fill="#94a3b8">Validación y auspicio con SAU, AUA y EAU.</text>

    <circle cx="4" cy="173" r="3" fill="#cbd5e1" />
    <text x="16" y="176" fill="#ffffff" font-weight="700" font-size="13">Comités de Ética e I+D</text>
    <text x="16" y="192" fill="#94a3b8">Protocolos con tomografías anonimizadas.</text>

    <circle cx="4" cy="215" r="3" fill="#cbd5e1" />
    <text x="16" y="218" fill="#ffffff" font-weight="700" font-size="13">Infraestructura Cloud Médica</text>
    <text x="16" y="234" fill="#94a3b8">Servidores GPU certificados HIPAA/GDPR.</text>
  </g>

  <!-- 2. Actividades Clave -->
  <rect x="422" y="112" width="348" height="303" rx="12" fill="#0d1117" stroke="#64748b" stroke-width="2" />
  <text x="442" y="142" fill="#cbd5e1" font-size="18" font-weight="700">Actividades Clave</text>
  <g transform="translate(442, 172)" fill="#cbd5e1" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#cbd5e1" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Entrenamiento y Tuning IA</text>
    <text x="16" y="24" fill="#94a3b8">Segmentación, gradientes HU y rim sign.</text>

    <circle cx="4" cy="47" r="3" fill="#cbd5e1" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Integración DICOM / PACS</text>
    <text x="16" y="66" fill="#94a3b8">Lectura automática de estudios de guardia.</text>

    <circle cx="4" cy="89" r="3" fill="#cbd5e1" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Validación Clínica Multicéntrica</text>
    <text x="16" y="108" fill="#94a3b8">Ensayos retrospectivos y de concordancia.</text>

    <circle cx="4" cy="131" r="3" fill="#cbd5e1" />
    <text x="16" y="134" fill="#ffffff" font-weight="700" font-size="13">Regulación SaMD</text>
    <text x="16" y="150" fill="#94a3b8">Certificación médica ante organismos de salud.</text>
  </g>

  <!-- 3. Recursos Clave -->
  <rect x="422" y="429" width="348" height="303" rx="12" fill="#0d1117" stroke="#64748b" stroke-width="2" />
  <text x="442" y="459" fill="#cbd5e1" font-size="18" font-weight="700">Recursos Clave</text>
  <g transform="translate(442, 489)" fill="#cbd5e1" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#cbd5e1" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Dataset Gold Standard</text>
    <text x="16" y="24" fill="#94a3b8">TC con confirmación quirúrgica y evolutiva.</text>

    <circle cx="4" cy="47" r="3" fill="#cbd5e1" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Algoritmo Multimodal Propietario</text>
    <text x="16" y="66" fill="#94a3b8">Radiómica avanzada + Deep Learning.</text>

    <circle cx="4" cy="89" r="3" fill="#cbd5e1" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Equipo Interdisciplinario</text>
    <text x="16" y="108" fill="#94a3b8">Urólogos, radiólogos y bioinformáticos.</text>

    <circle cx="4" cy="131" r="3" fill="#cbd5e1" />
    <text x="16" y="134" fill="#ffffff" font-weight="700" font-size="13">Infraestructura GPU</text>
    <text x="16" y="150" fill="#94a3b8">Clúster optimizado para inferencia en &lt; 1 seg.</text>
  </g>

  <!-- 4. Propuesta de Valor (HERO) -->
  <rect x="784" y="112" width="348" height="620" rx="12" fill="url(#heroGrad)" stroke="#b0df12" stroke-width="3" />
  <text x="804" y="142" fill="#b0df12" font-size="19" font-weight="800">Propuesta de Valor</text>
  <g transform="translate(804, 172)" fill="#b0df12" font-size="12">
    <circle cx="4" cy="5" r="3.5" fill="#b0df12" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13.5">Diferenciación Inmediata (&lt; 5 s)</text>
    <text x="16" y="25" fill="#cbd5e1">Diagnóstico inequívoco lito distal vs. flebolito.</text>

    <circle cx="4" cy="52" r="3.5" fill="#b0df12" />
    <text x="16" y="55" fill="#ffffff" font-weight="700" font-size="13.5">Cero Intervenciones Inútiles</text>
    <text x="16" y="72" fill="#cbd5e1">Evita cirugías invasivas (ureteroscopías)</text>
    <text x="16" y="88" fill="#cbd5e1">en calcificaciones vasculares benignas.</text>

    <circle cx="4" cy="115" r="3.5" fill="#b0df12" />
    <text x="16" y="118" fill="#ffffff" font-weight="700" font-size="13.5">Seguridad Crítica del Paciente</text>
    <text x="16" y="135" fill="#cbd5e1">Previene uropatía obstructiva grave</text>
    <text x="16" y="151" fill="#cbd5e1">o sepsis no detectada a tiempo.</text>

    <circle cx="4" cy="178" r="3.5" fill="#b0df12" />
    <text x="16" y="181" fill="#ffffff" font-weight="700" font-size="13.5">Ahorro y Eficiencia Hospitalaria</text>
    <text x="16" y="198" fill="#cbd5e1">Menos tomografías repetidas, menor</text>
    <text x="16" y="214" fill="#cbd5e1">radiación y menor tiempo en guardia.</text>

    <circle cx="4" cy="241" r="3.5" fill="#b0df12" />
    <text x="16" y="244" fill="#ffffff" font-weight="700" font-size="13.5">Score Urológico Explicable</text>
    <text x="16" y="261" fill="#cbd5e1">Informe auditable con probabilidad %,</text>
    <text x="16" y="277" fill="#cbd5e1">diámetro, HU y rim sign.</text>
  </g>

  <!-- 5. Relaciones con Clientes -->
  <rect x="1146" y="112" width="348" height="303" rx="12" fill="#0d1117" stroke="#b0df12" stroke-width="2" />
  <text x="1166" y="142" fill="#b0df12" font-size="18" font-weight="700">Relaciones con Clientes</text>
  <g transform="translate(1166, 172)" fill="#b0df12" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#b0df12" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Copiloto Clínico No Invasivo</text>
    <text x="16" y="24" fill="#cbd5e1">Segunda opinión ágil que apoya al médico.</text>

    <circle cx="4" cy="47" r="3" fill="#b0df12" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Soporte Médico Especializado 24/7</text>
    <text x="16" y="66" fill="#cbd5e1">Atención prioritaria a servicios de urgencias.</text>

    <circle cx="4" cy="89" r="3" fill="#b0df12" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Onboarding en 15 Minutos</text>
    <text x="16" y="108" fill="#cbd5e1">Capacitación sin curva compleja de uso.</text>

    <circle cx="4" cy="131" r="3" fill="#b0df12" />
    <text x="16" y="134" fill="#ffffff" font-weight="700" font-size="13">Colaboración Científica</text>
    <text x="16" y="150" fill="#cbd5e1">Publicación de casuísticas y papers conjuntos.</text>
  </g>

  <!-- 6. Canales -->
  <rect x="1146" y="429" width="348" height="303" rx="12" fill="#0d1117" stroke="#b0df12" stroke-width="2" />
  <text x="1166" y="459" fill="#b0df12" font-size="18" font-weight="700">Canales</text>
  <g transform="translate(1166, 489)" fill="#b0df12" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#b0df12" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Integración PACS / RIS</text>
    <text x="16" y="24" fill="#cbd5e1">Visualización nativa en estación médica.</text>

    <circle cx="4" cy="47" r="3" fill="#b0df12" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Plataforma Web SaaS Segura</text>
    <text x="16" y="66" fill="#cbd5e1">Interconsultas remotas y segunda opinión.</text>

    <circle cx="4" cy="89" r="3" fill="#b0df12" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Congresos Médicos</text>
    <text x="16" y="108" fill="#cbd5e1">Demos en vivo (SAU, EAU, Congreso I+I+I).</text>

    <circle cx="4" cy="131" r="3" fill="#b0df12" />
    <text x="16" y="134" fill="#ffffff" font-weight="700" font-size="13">Venta Institucional B2B</text>
    <text x="16" y="150" fill="#cbd5e1">Contratación con Direcciones Médicas.</text>
  </g>

  <!-- 7. Segmento de Clientes -->
  <rect x="1508" y="112" width="352" height="620" rx="12" fill="#0d1117" stroke="#b0df12" stroke-width="2" />
  <text x="1528" y="142" fill="#b0df12" font-size="18" font-weight="700">Segmento de Clientes</text>
  <g transform="translate(1528, 172)" fill="#b0df12" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#b0df12" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Hospitales y Sanatorios Privados</text>
    <text x="16" y="24" fill="#cbd5e1">Centros con alta demanda en guardias.</text>

    <circle cx="4" cy="47" r="3" fill="#b0df12" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Servicios de Diagnóstico por Imágenes</text>
    <text x="16" y="66" fill="#cbd5e1">Estandarización de informes urológicos.</text>

    <circle cx="4" cy="89" r="3" fill="#b0df12" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Médicos de Urgencias y Residentes</text>
    <text x="16" y="108" fill="#cbd5e1">Decisión segura en guardias nocturnas.</text>

    <circle cx="4" cy="131" r="3" fill="#b0df12" />
    <text x="16" y="134" fill="#ffffff" font-weight="700" font-size="13">Urólogos Tratantes</text>
    <text x="16" y="150" fill="#cbd5e1">Confirmación previa a instrumentar la vía.</text>

    <circle cx="4" cy="173" r="3" fill="#b0df12" />
    <text x="16" y="176" fill="#ffffff" font-weight="700" font-size="13">Redes de Teleradiología</text>
    <text x="16" y="192" fill="#cbd5e1">Lectura masiva de tomografías a distancia.</text>
  </g>

  <!-- 8. Estructura de Costos -->
  <rect x="60" y="746" width="893" height="296" rx="12" fill="#0d1117" stroke="#ffffff" stroke-width="2" />
  <text x="80" y="776" fill="#ffffff" font-size="18" font-weight="700">Estructura de Costos</text>
  <!-- Col 1 -->
  <g transform="translate(80, 804)" fill="#ffffff" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#ffffff" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">I+D e Inteligencia Artificial</text>
    <text x="16" y="24" fill="#94a3b8">Modelos de radiómica y redes convolucionales.</text>

    <circle cx="4" cy="47" r="3" fill="#ffffff" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Infraestructura Cloud Médica</text>
    <text x="16" y="66" fill="#94a3b8">GPU de inferencia y almacenamiento HIPAA.</text>

    <circle cx="4" cy="89" r="3" fill="#ffffff" />
    <text x="16" y="92" fill="#ffffff" font-weight="700" font-size="13">Certificaciones y Regulación SaMD</text>
    <text x="16" y="108" fill="#94a3b8">Ensayos clínicos y homologación sanitaria.</text>
  </g>
  <!-- Col 2 -->
  <g transform="translate(520, 804)" fill="#ffffff" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#ffffff" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Curaduría de Datasets</text>
    <text x="16" y="24" fill="#94a3b8">Anonimización y etiquetado con doble ciego.</text>

    <circle cx="4" cy="47" r="3" fill="#ffffff" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Operaciones y Despliegue B2B</text>
    <text x="16" y="66" fill="#94a3b8">Soporte técnico 24/7 e integración hospitalaria.</text>
  </g>

  <!-- 9. Fuentes de Ingresos -->
  <rect x="967" y="746" width="893" height="296" rx="12" fill="#0d1117" stroke="#b0df12" stroke-width="2" />
  <text x="987" y="776" fill="#b0df12" font-size="18" font-weight="700">Fuentes de Ingresos</text>
  <!-- Col 1 -->
  <g transform="translate(987, 804)" fill="#b0df12" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#b0df12" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Suscripción SaaS Hospitalaria (B2B)</text>
    <text x="16" y="24" fill="#cbd5e1">Tarifa anual por servicio de guardia o imágenes.</text>

    <circle cx="4" cy="47" r="3" fill="#b0df12" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Modelo Pay-Per-Scan</text>
    <text x="16" y="66" fill="#cbd5e1">Tarifa flexible por estudio para teleradiología.</text>
  </g>
  <!-- Col 2 -->
  <g transform="translate(1420, 804)" fill="#b0df12" font-size="12">
    <circle cx="4" cy="5" r="3" fill="#b0df12" />
    <text x="16" y="8" fill="#ffffff" font-weight="700" font-size="13">Licencias Enterprise On-Premise</text>
    <text x="16" y="24" fill="#cbd5e1">Instalación local en redes de alta seguridad.</text>

    <circle cx="4" cy="47" r="3" fill="#b0df12" />
    <text x="16" y="50" fill="#ffffff" font-weight="700" font-size="13">Módulo de Auditoría Institucional</text>
    <text x="16" y="66" fill="#cbd5e1">Analítica sobre reducción de costos y errores.</text>
  </g>
</svg>"""

with open("static/canvas_litia.svg", "w", encoding="utf-8") as f:
    f.write(SVG_TEMPLATE)

print("Saved SVG: static/canvas_litia.svg")
