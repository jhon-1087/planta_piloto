"""
Dashboard de seguimiento y control del proyecto SADCM (EVM + riesgos + KPIs + informe semanal)
Prolácteos Roldanillo · línea de queso doble crema estirable
Entrega inicial: herramienta creada y SIN datos de ejecución.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ==================== CONFIGURACIÓN ====================
st.set_page_config(
    page_title="Dashboard | SADCM Prolácteos Roldanillo",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== ESTILOS ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #1F4E79 0%, #2E75B6 100%);
        padding: 1.4rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.2rem;
    }
    .main-header h1 { color: white !important; margin: 0; font-size: 1.6rem; font-weight: 700; }
    .main-header p { color: #D6EAF8; margin: 0.25rem 0 0 0; font-size: 0.9rem; }

    .kpi-card {
        background: white;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 1rem 0.8rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.07);
        height: 100%;
    }
    .kpi-value { font-size: 1.5rem; font-weight: 700; margin: 0.3rem 0; }
    .kpi-label { font-size: 0.75rem; color: #6B7280; font-weight: 600; text-transform: uppercase; letter-spacing: 0.4px; }
    .kpi-status {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 16px;
        font-size: 0.7rem;
        font-weight: 600;
        margin-top: 0.3rem;
    }

    .status-verde { background: #D1FAE5; color: #065F46; }
    .status-amarillo { background: #FEF3C7; color: #92400E; }
    .status-rojo { background: #FEE2E2; color: #991B1B; }
    .status-neutro { background: #E5E7EB; color: #374151; }

    .section-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #1F4E79;
        margin: 1.2rem 0 0.7rem 0;
        padding-bottom: 0.35rem;
        border-bottom: 2px solid #E5E7EB;
    }

    .trigger-activar {
        background: #FEF2F2;
        border-left: 4px solid #DC2626;
        padding: 0.75rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.55rem;
        font-size: 0.9rem;
    }
    .trigger-ok {
        background: #F0FDF4;
        border-left: 4px solid #16A34A;
        padding: 0.75rem 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 0.55rem;
        font-size: 0.9rem;
    }

    .risk-card {
        background: white;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.6rem;
    }
    .risk-activar { background: #FEE2E2; color: #991B1B; font-weight: 600; padding: 0.2rem 0.55rem; border-radius: 6px; font-size: 0.78rem; }
    .risk-ok { background: #D1FAE5; color: #065F46; font-weight: 600; padding: 0.2rem 0.55rem; border-radius: 6px; font-size: 0.78rem; }

    div[data-testid="stSidebar"] { background: #F8FAFC; }
</style>
""", unsafe_allow_html=True)

# ==================== PARÁMETROS Y LÍNEA BASE ====================
COSTO_BASE = 90_985_073
RESERVA_INICIAL = 9_098_507
BAC = COSTO_BASE + RESERVA_INICIAL  # $100.083.580

SST_CONSULTORIA = 3_080_000   # 44 h a $70.000
SST_CONTROLES_COT = 2_330_000
SST_CONTROLES_RESERVA = 1_300_000  # Guardas, LOTO, EPP y señalización cargados a reserva
SST_FINANCIADO = SST_CONSULTORIA + SST_CONTROLES_RESERVA  # $4.380.000
RESERVA_TRAS_SST = RESERVA_INICIAL - SST_FINANCIADO  # $4.718.507
RESERVA_MINIMA = 500_000  # $0,5 M
ACCIDENTE_GRAVE_EST = 15_000_000

TOL_SV_CV = 0.05
TOL_EAC = 0.10
LIM_VERDE = 0.95
LIM_ROJO = 0.90
LIM_VERDE_SUP = 1.05

UMBRAL_SV_CV = BAC * TOL_SV_CV          # $2.962.121,70 (~$2.962.122)
EAC_MIN_RANGO = BAC * (1 - TOL_EAC)     # $53.318.190,60 (~$53.318.191)
EAC_MAX_RANGO = BAC * (1 + TOL_EAC)     # $65.166.677,40 (~$65.166.677)

# Línea base (PV acumulado, Curva S del Anexo D). EV y AC quedan vacíos: se cargan con datos reales de ejecución.
DATOS_MENSUALES = {
    1: {"periodo": "24/08/2026 a 25/09/2026 (S1–S5)", "pv": 43_644_451, "pct_pv": 43.6, "ev": None, "ac": None},
    2: {"periodo": "28/09/2026 a 23/10/2026 (S6–S9)", "pv": 64_376_852, "pct_pv": 64.3, "ev": None, "ac": None},
    3: {"periodo": "26/10/2026 a 20/11/2026 (S10–S13)", "pv": 71_401_046, "pct_pv": 71.3, "ev": None, "ac": None},
    4: {"periodo": "23/11/2026 a 18/12/2026 (S14–S17)", "pv": 85_889_434, "pct_pv": 85.8, "ev": None, "ac": None},
    5: {"periodo": "21/12/2026 a 22/01/2027 (S18–S22)", "pv": 96_522_897, "pct_pv": 96.4, "ev": None, "ac": None},
    6: {"periodo": "25/01/2027 a 19/02/2027 (S23–S26)", "pv": 100_083_580, "pct_pv": 100.0, "ev": None, "ac": None},
}

RIESGOS = [
    {
        "id": "R1", "orden": 1, "cat": "Seguridad",
        "nombre": "Atrapamiento o arranque intempestivo del agitador y los actuadores",
        "p": 3, "i": 4, "pxi": 12, "nivel": "🟥 Crítico", "estrategia": "Mitigar",
        "disparador": "Casi accidente, falla de un enclavamiento en prueba o arranque no comandado",
        "responsable": "Responsable SST e ingeniero de control",
        "costo_resp": "$1.380.000 (enclavamientos $450k, paro emergencia $280k, guardas $650k)",
        "residual": "P1 × I4 = 4 · 🟨 Medio",
        "acciones": "Enclavamiento lógico en LabVIEW al abrir compuerta, paro de emergencia en tablero IP65, guardas sobre boca del tanque, LOTO antes de intervenir aspa y simulación previa a relés reales."
    },
    {
        "id": "R2", "orden": 2, "cat": "Adquisiciones",
        "nombre": "Retraso en la importación y entrega del controlador y los equipos",
        "p": 3, "i": 3, "pxi": 9, "nivel": "🟥 Crítico", "estrategia": "Mitigar",
        "disparador": "SPI < 0,95 al cierre del Mes 1, o entrega confirmada con > 1 semana de atraso",
        "responsable": "Gerente del proyecto",
        "costo_resp": "Sin costo adicional (gestión de compras)",
        "residual": "P2 × I2 = 4 · 🟨 Medio",
        "acciones": "Emitir orden de compra al aprobar ingeniería de detalle, cotizar proveedor alterno con stock local, seguimiento semanal de envío y mantener 1 semana de holgura."
    },
    {
        "id": "R3", "orden": 3, "cat": "Cronograma",
        "nombre": "Montaje más largo de lo planificado (soldadura, permisos, cierre de zona, vapor)",
        "p": 3, "i": 3, "pxi": 9, "nivel": "🟥 Crítico", "estrategia": "Mitigar",
        "disparador": "Atraso > 1 semana en actividad de montaje, o SPI < 0,95",
        "responsable": "Líder técnico de montaje",
        "costo_resp": "Sin costo adicional (planeación)",
        "residual": "P2 × I3 = 6 · 🟧 Alto",
        "acciones": "Tramitar permisos de alturas y trabajo en caliente antes de iniciar, confirmar soldador/electricista con 2 semanas de anticipación, programar cierre en baja producción y preensamblar tubería."
    },
    {
        "id": "R4", "orden": 4, "cat": "Costo",
        "nombre": "Reserva insuficiente tras financiar el SST (queda ≈ $4,7 M)",
        "p": 3, "i": 3, "pxi": 9, "nivel": "🟥 Crítico", "estrategia": "Mitigar",
        "disparador": "Reserva disponible < $0,5 M, o CPI < 0,95",
        "responsable": "Gerente del proyecto",
        "costo_resp": "Sin costo (reserva de gestión la aprueba el patrocinador)",
        "residual": "P2 × I3 = 6 · 🟧 Alto",
        "acciones": "No comprometer reserva sin aprobación del gerente del proyecto, congelar alcance con control de cambios, compras a precio cerrado y solicitar reserva de gestión al patrocinador."
    },
    {
        "id": "R5", "orden": 5, "cat": "Seguridad",
        "nombre": "Accidente por vapor (quemadura, fuga, golpe de ariete)",
        "p": 2, "i": 4, "pxi": 8, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Fuga de vapor o casi accidente reportado",
        "responsable": "Responsable SST",
        "costo_resp": "$650.000 compartido con R6 (LOTO $180k, EPP $350k, señalización $120k)",
        "residual": "P1 × I4 = 4 · 🟨 Medio",
        "acciones": "LOTO y bloqueo de válvulas de vapor, trampas y seccionamiento, aislamiento térmico y señalización, procedimiento de trabajo en caliente, EPP térmico y prueba hidrostática previa."
    },
    {
        "id": "R6", "orden": 6, "cat": "Seguridad",
        "nombre": "Choque o energización accidental en 220 VAC por falta de bloqueo LOTO",
        "p": 2, "i": 4, "pxi": 8, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Tensión inesperada en tablero o incidente eléctrico",
        "responsable": "Responsable SST y líder eléctrico",
        "costo_resp": "Incluido en el costo de R5",
        "residual": "P1 × I4 = 4 · 🟨 Medio",
        "acciones": "LOTO antes de intervenir tableros, tablero IP65 con puesta a tierra, personal competente (RETIE), EPP dieléctrico y verificación de ausencia de tensión."
    },
    {
        "id": "R7", "orden": 7, "cat": "Calidad e inocuidad",
        "nombre": "Contaminación del producto por soldadura, materiales no sanitarios o residuos",
        "p": 2, "i": 3, "pxi": 6, "nivel": "🟧 Alto", "estrategia": "Evitar",
        "disparador": "Residuos o falla en inspección previa al arranque",
        "responsable": "Líder técnico de montaje y calidad del cliente",
        "costo_resp": "Sin costo adicional (dentro del montaje)",
        "residual": "P1 × I3 = 3 · 🟨 Medio",
        "acciones": "Evitar soldadura en contacto con producto usando conexiones clamp acero inoxidable 304, limpieza/desinfección previa, pruebas con agua y plan de inocuidad acordado."
    },
    {
        "id": "R8", "orden": 8, "cat": "Técnico",
        "nombre": "Control de temperatura deficiente (sintonía PID, retardo vapor, válvulas/trampas)",
        "p": 2, "i": 3, "pxi": 6, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Temperatura fuera de 32–37 °C en pruebas de sintonía",
        "responsable": "Ingeniero de control",
        "costo_resp": "Dentro de programación (APU 1.4)",
        "residual": "P1 × I3 = 3 · 🟨 Medio",
        "acciones": "Simular lazos en LabVIEW antes de planta, sintonía escalonada con agua, límite de temperatura por hardware independiente de software y verificar dimensionamiento."
    },
    {
        "id": "R9", "orden": 9, "cat": "Alcance",
        "nombre": "No alcanzar las metas del piloto (pérdida de leche de 40 a 12 L/día)",
        "p": 2, "i": 3, "pxi": 6, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Tras 3 lotes, pérdida promedio > 26 L/día",
        "responsable": "Gerente del proyecto e ingeniero de control",
        "costo_resp": "Dentro de puesta en marcha (APU 1.7)",
        "residual": "P1 × I3 = 3 · 🟨 Medio",
        "acciones": "Medir línea base de pérdida antes del montaje, fijar criterios con el cliente, registrar los 10 lotes del piloto y ajustar sintonía entre lotes."
    },
    {
        "id": "R10", "orden": 10, "cat": "Técnico",
        "nombre": "Fallas de señal: ruido eléctrico, puesta a tierra o enlace ESP32–LabVIEW inestable",
        "p": 3, "i": 2, "pxi": 6, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Pérdida de paquetes > 5% o desconexiones en pruebas",
        "responsable": "Ingeniero de control",
        "costo_resp": "Dentro de red y estación SCADA (APU 1.2.5)",
        "residual": "P2 × I2 = 4 · 🟨 Medio",
        "acciones": "Medir RSSI en sitio antes de instalar, antena externa y canal libre, respaldo cableado, estado seguro en ESP32 ante pérdida de enlace y cable apantallado/tierra."
    },
    {
        "id": "R11", "orden": 11, "cat": "Externo",
        "nombre": "Acceso limitado a la planta, ventanas de parada cortas o cambios de alcance",
        "p": 3, "i": 2, "pxi": 6, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Solicitud de cambio o ventana de parada negada",
        "responsable": "Gerente del proyecto",
        "costo_resp": "Sin costo",
        "residual": "P2 × I2 = 4 · 🟨 Medio",
        "acciones": "Acta de alcance firmada, cronograma de paradas acordado con producción y control formal de cambios evaluando alcance, plazo y costo."
    },
    {
        "id": "R12", "orden": 12, "cat": "Técnico",
        "nombre": "Interferencias con instalaciones existentes por falta de levantamiento previo",
        "p": 3, "i": 2, "pxi": 6, "nivel": "🟧 Alto", "estrategia": "Mitigar",
        "disparador": "Hallazgo que obligue a rediseñar una ruta",
        "responsable": "Líder técnico de montaje",
        "costo_resp": "Dentro de ingeniería de detalle (APU 1.1)",
        "residual": "P1 × I2 = 2 · 🟩 Bajo",
        "acciones": "Levantamiento en sitio con medición y fotografías antes de ingeniería de detalle, revisión con mantenimiento y holgura en rutas de tuberías y bandejas."
    },
    {
        "id": "R13", "orden": 13, "cat": "Adquisiciones",
        "nombre": "Sensores, válvulas o equipos defectuosos, descalibrados o incompatibles",
        "p": 2, "i": 2, "pxi": 4, "nivel": "🟨 Medio", "estrategia": "Transferir",
        "disparador": "Elemento que falla en inspección de recepción",
        "responsable": "Compras e ingeniero de control",
        "costo_resp": "Sin costo adicional (garantía del proveedor)",
        "residual": "P1 × I2 = 2 · 🟩 Bajo",
        "acciones": "Garantía y devolución por escrito, inspección/calibración en recepción con certificados y repuesto de elementos críticos (temperatura y celda de carga)."
    },
    {
        "id": "R14", "orden": 14, "cat": "Operación",
        "nombre": "Operarios sin capacitación suficiente o que puentean el sistema",
        "p": 2, "i": 2, "pxi": 4, "nivel": "🟨 Medio", "estrategia": "Mitigar",
        "disparador": "Operario que no aprueba evaluación práctica o se detecta bypass",
        "responsable": "Ingeniero de control",
        "costo_resp": "$300.000 de capacitación en sintonía PID y fallas (APU 1.6)",
        "residual": "P1 × I2 = 2 · 🟩 Bajo",
        "acciones": "Capacitación práctica en operación, fallas y sintonía básica, manual de operación, acompañamiento en piloto y bloqueo de bypass con contraseña."
    },
    {
        "id": "R15", "orden": 15, "cat": "Costo",
        "nombre": "Alza del dólar o del acero inoxidable (licencia LabVIEW $10,5 M en USD)",
        "p": 2, "i": 2, "pxi": 4, "nivel": "🟨 Medio", "estrategia": "Transferir",
        "disparador": "TRM > $3.354 (5% sobre $3.194,44) antes de pagar",
        "responsable": "Gerente del proyecto",
        "costo_resp": "Sin costo adicional",
        "residual": "P1 × I2 = 2 · 🟩 Bajo",
        "acciones": "Cotizaciones con precio y vigencia fijos y compra de licencia LabVIEW en el Mes 1."
    },
    {
        "id": "R16", "orden": 16, "cat": "Seguridad de la información",
        "nombre": "Pérdida de datos o acceso no autorizado al SCADA",
        "p": 1, "i": 2, "pxi": 2, "nivel": "🟩 Bajo", "estrategia": "Aceptar",
        "disparador": "Intento de acceso no autorizado o pérdida de respaldo",
        "responsable": "Ingeniero de control",
        "costo_resp": "Sin costo",
        "residual": "P1 × I2 = 2 · 🟩 Bajo (aceptado)",
        "acciones": "Aceptar con controles básicos: usuarios y contraseñas, red aislada de la red del cliente y respaldos periódicos."
    },
]

CONTROLES_SST_DETALLE = [
    {"Control / Ítem": "Enclavamientos", "Valor": 450_000},
    {"Control / Ítem": "Paro de emergencia", "Valor": 280_000},
    {"Control / Ítem": "Guardas", "Valor": 650_000},
    {"Control / Ítem": "LOTO", "Valor": 180_000},
    {"Control / Ítem": "EPP", "Valor": 350_000},
    {"Control / Ítem": "Señalización", "Valor": 120_000},
    {"Control / Ítem": "Capacitación en sintonía PID y fallas", "Valor": 300_000},
]

ENTREGABLES_BASE = [
    {"Entregable": "1.1 Ingeniería de detalle", "Avance %": 0, "Estado": "Pendiente"},
    {"Entregable": "1.2 Adquisiciones", "Avance %": 0, "Estado": "Pendiente"},
    {"Entregable": "1.3 Montaje", "Avance %": 0, "Estado": "Pendiente"},
    {"Entregable": "1.4 Programación y SCADA", "Avance %": 0, "Estado": "Pendiente"},
    {"Entregable": "1.5 Integración y documentación", "Avance %": 0, "Estado": "Pendiente"},
    {"Entregable": "1.6 Capacitación", "Avance %": 0, "Estado": "Pendiente"},
    {"Entregable": "1.7 Puesta en marcha y piloto", "Avance %": 0, "Estado": "Pendiente"},
]

# ==================== FUNCIONES ====================
def fmt_money(v):
    if v is None:
        return "—"
    return f"${v:,.0f}".replace(",", ".")

def fmt_mm(v):
    if v is None:
        return "—"
    return f"${v/1_000_000:,.1f} M".replace(",", "X").replace(".", ",").replace("X", ".")

def fmt_idx(v):
    if v is None:
        return "—"
    return f"{v:.2f}".replace(".", ",")

def estado_indice(val):
    if val is None:
        return "s/d", "neutro"
    if val < LIM_ROJO:
        return "ROJO", "rojo"
    if val < LIM_VERDE:
        return "AMARILLO", "amarillo"
    if val <= LIM_VERDE_SUP:
        return "VERDE", "verde"
    return "VERIFICAR (>1,05)", "amarillo"

def estado_var(val):
    if val is None:
        return "s/d", "neutro"
    if val < -UMBRAL_SV_CV:
        return "FUERA DE UMBRAL", "rojo"
    if val > UMBRAL_SV_CV:
        return "FUERA DE UMBRAL (+)", "amarillo"
    return "DENTRO (±5% BAC)", "verde"

def estado_eac(eac):
    if eac is None:
        return "s/d", "neutro"
    if eac > EAC_MAX_RANGO:
        return "ESCALAR AL PATROCINADOR", "rojo"
    if eac < EAC_MIN_RANGO:
        return "VERIFICAR (< -10%)", "amarillo"
    return "DENTRO DE BAC ±10%", "verde"

def estado_reserva(reserva):
    if reserva is None:
        return "s/d", "neutro"
    if reserva < 0:
        return "AGOTADA: SOLICITAR GESTIÓN", "rojo"
    if reserva < RESERVA_MINIMA:
        return "BAJO $0,5 M", "rojo"
    return "SUFICIENTE", "verde"

# ==================== SIDEBAR ====================
st.sidebar.markdown("## 🏭 SADCM · Prolácteos Roldanillo")
st.sidebar.markdown("**Línea de queso doble crema estirable**")
st.sidebar.caption("Registro semanal (viernes) · Corte mensual al cierre de cada mes del cronograma")
st.sidebar.markdown("---")

mes_corte = st.sidebar.selectbox(
    "Mes de corte (1 a 6)",
    options=[1, 2, 3, 4, 5, 6],
    index=0,
    format_func=lambda x: f"Mes {x} — {DATOS_MENSUALES[x]['periodo']}"
)

st.sidebar.markdown("### Datos del corte y eventos")
datos_mes = DATOS_MENSUALES[mes_corte]
pv = datos_mes["pv"]

ev_default = datos_mes["ev"] if datos_mes["ev"] is not None else 0
ac_default = datos_mes["ac"] if datos_mes["ac"] is not None else 0

st.sidebar.caption("Campos vacíos (0) = sin datos de ejecución. Se cargan cada viernes con el avance validado y los costos registrados.")
ev = st.sidebar.number_input("EV acumulado (COP) · valor ganado", min_value=0, value=int(ev_default), step=100_000, format="%d")
ac = st.sidebar.number_input("AC acumulado (COP) · costo real", min_value=0, value=int(ac_default), step=100_000, format="%d")
casi_accidentes = st.sidebar.number_input("Casi accidentes / incidentes SST", min_value=0, value=0, step=1)
atraso_rc_semana = st.sidebar.checkbox("Atraso > 1 semana en ruta crítica (PERT)", value=False)
trm_actual = st.sidebar.number_input("TRM actual (COP/USD)", min_value=2000.0, value=3194.44, step=10.0, format="%.2f")

st.sidebar.markdown("---")
st.sidebar.markdown(f"""
| Concepto | Valor |
|----------|-------|
| BAC | {fmt_money(BAC)} |
| Reserva inicial | {fmt_money(RESERVA_INICIAL)} |
| SST financiado | {fmt_money(SST_FINANCIADO)} |
| Reserva tras SST | {fmt_money(RESERVA_TRAS_SST)} |
| Umbral SV / CV | ±{fmt_money(UMBRAL_SV_CV)} |
| EAC máx. (+10%) | {fmt_money(EAC_MAX_RANGO)} |
""")

# ==================== CÁLCULOS ====================
hay_datos = (ev > 0) or (ac > 0)
spi = ev / pv if (pv and hay_datos) else None
cpi = ev / ac if (ac and hay_datos) else None
sv = (ev - pv) if hay_datos else None
cv = (ev - ac) if hay_datos else None
eac = BAC / cpi if (cpi and cpi > 0) else None

sobrecosto = max(0, ac - ev) if hay_datos else 0
reserva_disponible = RESERVA_TRAS_SST - sobrecosto

pct_ganado = (ev / BAC * 100) if (BAC and hay_datos) else None
pct_gastado = (ac / BAC * 100) if (BAC and hay_datos) else None

est_spi, cls_spi = estado_indice(spi)
est_cpi, cls_cpi = estado_indice(cpi)
est_sv, cls_sv = estado_var(sv)
est_cv, cls_cv = estado_var(cv)
est_eac, cls_eac = estado_eac(eac)
est_res, cls_res = estado_reserva(reserva_disponible)

disp_spi = spi is not None and spi < LIM_VERDE
disp_cpi = cpi is not None and cpi < LIM_VERDE
disp_sv = sv is not None and sv < -UMBRAL_SV_CV
disp_cv = cv is not None and cv < -UMBRAL_SV_CV
disp_eac = eac is not None and eac > EAC_MAX_RANGO
disp_res = reserva_disponible < RESERVA_MINIMA
disp_seg = casi_accidentes > 0
disp_trm = trm_actual > 3354.0

riesgos_activos = {
    "R1": disp_seg,
    "R2": disp_spi or disp_sv,
    "R3": disp_spi or disp_sv or atraso_rc_semana,
    "R4": disp_cpi or disp_cv or disp_eac or disp_res,
    "R5": disp_seg,
    "R6": disp_seg,
    "R7": False,
    "R8": False,
    "R9": False,
    "R10": disp_spi,
    "R11": disp_spi or atraso_rc_semana,
    "R12": False,
    "R13": disp_cpi,
    "R14": False,
    "R15": disp_cpi or disp_cv or disp_trm,
    "R16": False,
}

# ==================== HEADER ====================
st.markdown(f"""
<div class="main-header">
    <h1>Dashboard de seguimiento y control del proyecto</h1>
    <p>Proyecto SADCM · Prolácteos Roldanillo (queso doble crema estirable) &nbsp;|&nbsp; Mes {mes_corte}: {datos_mes['periodo']} &nbsp;|&nbsp; EVM + Riesgos + Informe Semanal</p>
</div>
""", unsafe_allow_html=True)

# ==================== KPIs ====================
c1, c2, c3, c4, c5, c6 = st.columns(6)
cards = [
    (c1, "SPI", fmt_idx(spi), est_spi, cls_spi, "#1F4E79"),
    (c2, "CPI", fmt_idx(cpi), est_cpi, cls_cpi, "#1F4E79"),
    (c3, "SV (COP)", fmt_money(sv), est_sv, cls_sv, "#1F4E79" if sv is None else ("#DC2626" if sv < 0 else "#059669")),
    (c4, "CV (COP)", fmt_money(cv), est_cv, cls_cv, "#1F4E79" if cv is None else ("#DC2626" if cv < 0 else "#059669")),
    (c5, "EAC Proyectado", fmt_money(eac), est_eac, cls_eac, "#1F4E79"),
    (c6, "Reserva Disp.", fmt_money(reserva_disponible), est_res, cls_res, "#DC2626" if reserva_disponible < RESERVA_MINIMA else "#059669"),
]
for col, lbl, val, est, cls, color in cards:
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{lbl}</div>
            <div class="kpi-value" style="color:{color}">{val}</div>
            <span class="kpi-status status-{cls}">{est}</span>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

b1, b2, b3, b4, b5, b6 = st.columns(6)
b1.metric("PV (Planificado)", fmt_mm(pv))
b2.metric("EV (Valor Ganado)", fmt_mm(ev if hay_datos else None))
b3.metric("AC (Costo Real)", fmt_mm(ac if hay_datos else None))
b4.metric("BAC (Línea Base)", fmt_mm(BAC))
b5.metric("% BAC Ganado", f"{pct_ganado:.1f}%" if pct_ganado is not None else "—")
b6.metric("% BAC Gastado", f"{pct_gastado:.1f}%" if pct_gastado is not None else "—")

if not hay_datos:
    st.info("Dashboard creado y sin datos de ejecución. Se alimenta desde la semana 1 con el avance validado (EV) y los costos registrados (AC). La línea base (PV, BAC y reserva) corresponde a la planeación aprobada.")

# ==================== TABS ====================
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "📈 Curva S y Desempeño",
    "🚨 Disparadores",
    "⚠️ Matriz R1–R16 y Mapa",
    "📋 Consolidado Mensual",
    "🛡️ SST y GTC 45",
    "📝 Informe Semanal",
    "🎯 KPIs del proyecto",
    "🔄 Fuentes y actualización"
])

# ----- TAB 1: CURVA S -----
with tab1:
    col_g1, col_g2 = st.columns([1.4, 1])

    with col_g1:
        st.markdown('<div class="section-title">Curva S acumulada (PV · EV · AC)</div>', unsafe_allow_html=True)
        meses_lbl, pv_vals, ev_vals, ac_vals = [], [], [], []
        for m in range(1, 7):
            d = DATOS_MENSUALES[m]
            meses_lbl.append(f"Mes {m}")
            pv_vals.append(d["pv"])
            if m < mes_corte:
                ev_vals.append(d["ev"])
                ac_vals.append(d["ac"])
            elif m == mes_corte:
                ev_vals.append(ev if hay_datos else None)
                ac_vals.append(ac if hay_datos else None)
            else:
                ev_vals.append(None)
                ac_vals.append(None)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=meses_lbl, y=pv_vals, name="PV (Planificado)", mode="lines+markers", line=dict(color="#3B82F6", width=3), marker=dict(size=8)))
        fig.add_trace(go.Scatter(x=meses_lbl, y=ev_vals, name="EV (Valor Ganado)", mode="lines+markers", line=dict(color="#10B981", width=3), marker=dict(size=8), connectgaps=False))
        fig.add_trace(go.Scatter(x=meses_lbl, y=ac_vals, name="AC (Costo Real)", mode="lines+markers", line=dict(color="#F59E0B", width=3), marker=dict(size=8), connectgaps=False))
        fig.add_hline(y=BAC, line_dash="dash", line_color="#6B7280", annotation_text=f"BAC {fmt_money(BAC)}", annotation_position="top left")
        fig.update_layout(
            height=380, margin=dict(l=20, r=20, t=30, b=20), yaxis_title="Valor acumulado (COP)",
            plot_bgcolor="white", paper_bgcolor="white", font=dict(family="Inter", size=12),
            yaxis=dict(gridcolor="#F3F4F6", tickformat="$,.0f", separatethousands=True), xaxis=dict(gridcolor="#F3F4F6"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1), hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_g2:
        st.markdown('<div class="section-title">Índices SPI y CPI por mes</div>', unsafe_allow_html=True)
        spi_hist, cpi_hist, meses_h = [], [], []
        for m in range(1, mes_corte + 1):
            d = DATOS_MENSUALES[m]
            e = (ev if hay_datos else None) if m == mes_corte else d["ev"]
            a = (ac if hay_datos else None) if m == mes_corte else d["ac"]
            p = d["pv"]
            if e and p:
                spi_hist.append(e / p)
                cpi_hist.append(e / a if a else None)
                meses_h.append(f"Mes {m}")

        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=meses_h, y=spi_hist, name="SPI", mode="lines+markers", line=dict(color="#3B82F6", width=3), marker=dict(size=9)))
        fig2.add_trace(go.Scatter(x=meses_h, y=cpi_hist, name="CPI", mode="lines+markers", line=dict(color="#8B5CF6", width=3), marker=dict(size=9)))
        fig2.add_hrect(y0=LIM_VERDE, y1=LIM_VERDE_SUP, fillcolor="green", opacity=0.08, line_width=0)
        fig2.add_hrect(y0=LIM_ROJO, y1=LIM_VERDE, fillcolor="yellow", opacity=0.10, line_width=0)
        fig2.add_hrect(y0=0.7, y1=LIM_ROJO, fillcolor="red", opacity=0.08, line_width=0)
        fig2.add_hline(y=1.0, line_dash="dot", line_color="#9CA3AF")
        fig2.update_layout(
            height=380, margin=dict(l=20, r=20, t=30, b=20), yaxis_title="Índice",
            plot_bgcolor="white", paper_bgcolor="white", font=dict(family="Inter", size=12),
            yaxis=dict(gridcolor="#F3F4F6", range=[0.7, 1.15]),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1), hovermode="x unified"
        )
        st.plotly_chart(fig2, use_container_width=True)

# ----- TAB 2: DISPARADORES -----
with tab2:
    st.markdown('<div class="section-title">Disparadores de los planes de respuesta</div>', unsafe_allow_html=True)
    if not hay_datos:
        st.caption("Sin datos de ejecución: ningún disparador se evalúa todavía.")

    disparadores = [
        {"ind": "SPI", "valor": fmt_idx(spi), "umbral": "< 0,95", "riesgos": "R2, R3, R10, R11", "activo": disp_spi, "accion": "Activar el plan de respuesta, revisar la ruta crítica y reportar al patrocinador."},
        {"ind": "CPI", "valor": fmt_idx(cpi), "umbral": "< 0,95", "riesgos": "R4, R13, R15", "activo": disp_cpi, "accion": "Revisar compras y mano de obra, congelar gastos no críticos y solicitar reserva de gestión."},
        {"ind": "SV", "valor": fmt_money(sv), "umbral": f"< −{fmt_money(UMBRAL_SV_CV)}", "riesgos": "R2, R3", "activo": disp_sv, "accion": "Replanificar y evaluar un cambio de línea base."},
        {"ind": "CV", "valor": fmt_money(cv), "umbral": f"< −{fmt_money(UMBRAL_SV_CV)}", "riesgos": "R4, R15", "activo": disp_cv, "accion": "Identificar la causa del sobrecosto y decidir con el patrocinador."},
        {"ind": "EAC", "valor": fmt_money(eac), "umbral": f"> {fmt_money(EAC_MAX_RANGO)}", "riesgos": "R4", "activo": disp_eac, "accion": "Escalar al patrocinador y tramitar un cambio formal de línea base."},
        {"ind": "Reserva disponible", "valor": fmt_money(reserva_disponible), "umbral": "< $500.000 ($0,5 M)", "riesgos": "R4", "activo": disp_res, "accion": "Solicitar reserva de gestión."},
        {"ind": "Evento de seguridad", "valor": f"{casi_accidentes} evento(s)" + (" · Atraso RC > 1 sem" if atraso_rc_semana else ""), "umbral": "Casi accidente o accidente", "riesgos": "R1, R5, R6", "activo": disp_seg, "accion": "Detener la actividad, investigar y revisar los controles."},
    ]

    for d in disparadores:
        if d["activo"]:
            st.markdown(f"""
            <div class="trigger-activar">
                <strong>🚨 {d['ind']}</strong> = {d['valor']} &nbsp;|&nbsp; Umbral: {d['umbral']} &nbsp;|&nbsp; Riesgos: {d['riesgos']}<br>
                <strong>ACTIVAR PLAN</strong> — {d['accion']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="trigger-ok">
                <strong>✅ {d['ind']}</strong> = {d['valor']} &nbsp;|&nbsp; Umbral: {d['umbral']} &nbsp;|&nbsp; Riesgos: {d['riesgos']}<br>
                Sin activar
            </div>
            """, unsafe_allow_html=True)

# ----- TAB 3: MATRIZ R1–R16 Y MAPA -----
with tab3:
    st.markdown('<div class="section-title">Mapa de calor inicial (Probabilidad × Impacto — R1 a R16)</div>', unsafe_allow_html=True)

    grid_mapa = pd.DataFrame(
        [
            ["🟨", "🟧", "🟥", "🟥"],
            ["🟨", "🟧 R10, R11, R12", "🟥 R2, R3, R4", "🟥 R1"],
            ["🟩", "🟨 R13, R14, R15", "🟧 R7, R8, R9", "🟧 R5, R6"],
            ["🟩", "🟩 R16", "🟨", "🟨"],
        ],
        index=[
            "4 · Alta (>30%)",
            "3 · Media-alta (15–30%)",
            "2 · Media-baja (5–15%)",
            "1 · Baja (<5%)",
        ],
        columns=[
            "1 · Bajo (<$0,6M / <1sem)",
            "2 · Medio-bajo ($0,6–1,8M / 1sem)",
            "3 · Medio-alto ($1,8–4,7M / 2–3sem)",
            "4 · Alto (>$4,7M / >3sem / lesión grave)",
        ],
    )
    st.dataframe(grid_mapa, use_container_width=True)
    st.caption("Tras el plan: pasan de 4 críticos y 8 altos a 0 críticos y 2 altos (R3 y R4), 9 medios y 5 bajos.")

    st.markdown('<div class="section-title">Registro priorizado de riesgos (R1 a R16)</div>', unsafe_allow_html=True)
    filtro_riesgo = st.radio(
        "Filtrar riesgos:",
        ["Todos (R1–R16)", "Prioritarios semanales (R1–R6)", "Solo activados por corte actual"],
        horizontal=True
    )

    for r in RIESGOS:
        activo = riesgos_activos[r["id"]]
        if filtro_riesgo == "Prioritarios semanales (R1–R6)" and r["orden"] > 6:
            continue
        if filtro_riesgo == "Solo activados por corte actual" and not activo:
            continue

        badge = '<span class="risk-activar">ACTIVADO EN CORTE</span>' if activo else '<span class="risk-ok">MONITOREO</span>'
        st.markdown(f"""
        <div class="risk-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem;">
                <div><strong>#{r['orden']} · {r['id']} ({r['cat']}) — {r['nombre']}</strong></div>
                <div>{badge}</div>
            </div>
            <div style="color:#6B7280; font-size:0.82rem; margin-top:0.3rem;">
                Inicial: <strong>P{r['p']} × I{r['i']} = {r['pxi']} ({r['nivel']})</strong> &nbsp;|&nbsp;
                Estrategia: <strong>{r['estrategia']}</strong> &nbsp;|&nbsp;
                Residual: <strong>{r['residual']}</strong>
            </div>
            <div style="color:#374151; font-size:0.86rem; margin-top:0.35rem;">
                <strong>Disparador:</strong> {r['disparador']} &nbsp;·&nbsp; <strong>Responsable:</strong> {r['responsable']}<br>
                <strong>Acciones:</strong> {r['acciones']}<br>
                <strong>Costo / Fuente:</strong> {r['costo_resp']}
            </div>
        </div>
        """, unsafe_allow_html=True)

# ----- TAB 4: CONSOLIDADO MENSUAL -----
with tab4:
    st.markdown('<div class="section-title">Línea base por mes (Curva S) y seguimiento</div>', unsafe_allow_html=True)
    filas = []
    for m in range(1, 7):
        d = DATOS_MENSUALES[m]
        e_val = (ev if hay_datos else None) if m == mes_corte else d["ev"]
        a_val = (ac if hay_datos else None) if m == mes_corte else d["ac"]
        p_val = d["pv"]

        spi_m = (e_val / p_val) if (e_val is not None and p_val) else None
        cpi_m = (e_val / a_val) if (e_val is not None and a_val) else None
        sv_m = (e_val - p_val) if e_val is not None else None
        cv_m = (e_val - a_val) if (e_val is not None and a_val is not None) else None

        filas.append({
            "Mes": f"Mes {m}" + (" (Corte)" if m == mes_corte else ""),
            "Periodo": d["periodo"],
            "% PV Acum.": f"{d['pct_pv']:.1f}%",
            "PV": fmt_money(p_val),
            "EV": fmt_money(e_val),
            "AC": fmt_money(a_val),
            "SV": fmt_money(sv_m),
            "CV": fmt_money(cv_m),
            "SPI": fmt_idx(spi_m),
            "CPI": fmt_idx(cpi_m),
        })
    st.dataframe(pd.DataFrame(filas), use_container_width=True, hide_index=True)

# ----- TAB 5: SST Y GTC 45 -----
with tab5:
    st.markdown('<div class="section-title">Anexo A — Relación IPEVRC (GTC 45) y costo-beneficio SST</div>', unsafe_allow_html=True)

    ahorro_neto = ACCIDENTE_GRAVE_EST - SST_CONTROLES_COT
    relacion_cb = ACCIDENTE_GRAVE_EST / SST_CONTROLES_COT

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Accidente grave estimado", fmt_money(ACCIDENTE_GRAVE_EST))
    s2.metric("Controles SST (cotización)", fmt_money(SST_CONTROLES_COT))
    s3.metric("Ahorro neto previsto", fmt_money(ahorro_neto))
    s4.metric("Relación costo-beneficio", f"{relacion_cb:.1f} a 1")

    st.markdown("""
* **Conexión IPEVRC (GTC 45):** los dos peligros de nivel Alto de la IPEVRC —atrapamiento por el agitador (NR 1080) y arranque intempestivo (NR 450)— corresponden al riesgo **R1**.
* **Montaje (R5 y R6):** cubren vapor y 220 VAC durante montaje, que la IPEVRC no contempla por centrarse en integración, sintonía y SCADA.
* **Consultoría SST:** $3.080.000 (44 horas a $70.000) respaldando R1, R5 y R6.
""")

    df_sst = pd.DataFrame(CONTROLES_SST_DETALLE)
    df_sst["Valor"] = df_sst["Valor"].map(fmt_money)
    st.dataframe(df_sst, use_container_width=True, hide_index=True)

# ----- TAB 6: INFORME SEMANAL -----
with tab6:
    st.markdown('<div class="section-title">Generador de informe de desempeño semanal</div>', unsafe_allow_html=True)
    st.caption("Sección 11 del plan de control: entrega semanal al patrocinador y al cliente.")

    col_inf1, col_inf2 = st.columns(2)
    with col_inf1:
        semana_nro = st.text_input("Semana / Fecha del informe", value=f"Semana {mes_corte} · Corte Mes {mes_corte} ({datos_mes['periodo']})")
        estado_rc = st.text_input("Ruta crítica (A–I, L–N)", value="Atraso > 1 semana reportado" if atraso_rc_semana else "En seguimiento sin atraso crítico > 1 semana")
    with col_inf2:
        cambios_txt = st.text_input("Cambios solicitados y decisión", value="Ninguno pendiente de aprobación.")
        acciones_txt = st.text_area("Próximas acciones y responsables", value="1. Revisar ruta crítica y compras (Gerente del proyecto y Compras).\n2. Verificar controles SST y casi accidentes (Responsable SST).\n3. Validar avance de entregables (Líder de montaje e Ing. de control).", height=95)

    st.markdown("**Avance físico por entregable de la EDT (editable):**")
    df_ent_edit = st.data_editor(
        pd.DataFrame(ENTREGABLES_BASE),
        use_container_width=True,
        hide_index=True,
        num_rows="fixed"
    )

    activos_lista = [r["id"] for r in RIESGOS if riesgos_activos[r["id"]]]
    riesgos_resumen = ", ".join(activos_lista) if activos_lista else "Ninguno activado en este corte (todos en monitoreo)."

    entregables_md = "\n".join(
        f"  - {row['Entregable']}: {row['Avance %']}% ({row['Estado']})"
        for _, row in df_ent_edit.iterrows()
    )

    informe_md = f"""# Informe de Desempeño Semanal — Proyecto SADCM · Prolácteos Roldanillo
**Periodo / Corte:** {semana_nro}

## 1. Desempeño EVM (Costo y Cronograma)
- **PV / EV / AC:** {fmt_money(pv)} / {fmt_money(ev if hay_datos else None)} / {fmt_money(ac if hay_datos else None)} (BAC: {fmt_money(BAC)})
- **SPI:** {fmt_idx(spi)} ({est_spi}) | **SV:** {fmt_money(sv)} ({est_sv})
- **CPI:** {fmt_idx(cpi)} ({est_cpi}) | **CV:** {fmt_money(cv)} ({est_cv})
- **EAC proyectado:** {fmt_money(eac)} ({est_eac})

## 2. Avance por entregable (EDT 1.1 a 1.7)
{entregables_md}

## 3. Ruta crítica y reserva disponible
- **Ruta crítica:** {estado_rc}
- **Reserva disponible:** {fmt_money(reserva_disponible)} ({est_res}; tras SST queda en {fmt_money(RESERVA_TRAS_SST)} y el mínimo es {fmt_money(RESERVA_MINIMA)})

## 4. Riesgos activados y seguridad (SST)
- **Riesgos activados:** {riesgos_resumen}
- **Indicadores SST:** {casi_accidentes} casi accidente(s) / incidente(s) registrado(s).

## 5. Cambios y próximas acciones
- **Cambios solicitados y decisión:** {cambios_txt}
- **Próximas acciones y responsables:**
{acciones_txt}
"""

    st.markdown('<div class="section-title">Vista previa del informe (listo para copiar o descargar)</div>', unsafe_allow_html=True)
    st.code(informe_md, language="markdown")

    st.download_button(
        label="⬇️ Descargar informe semanal (.md)",
        data=informe_md.encode("utf-8"),
        file_name=f"informe_semanal_mes_{mes_corte}.md",
        mime="text/markdown"
    )

# ----- TAB 7: KPIs DEL PROYECTO -----
with tab7:
    st.markdown('<div class="section-title">KPIs del proyecto (objetivos y beneficios del documento de formulación)</div>', unsafe_allow_html=True)
    st.caption("Se miden con el SCADA y los registros del piloto (semanas 14 a 24). Valor medido vacío hasta que existan mediciones reales.")
    KPIS = [
        {"KPI": "Pérdida de leche", "Línea base": "40 L/día", "Meta": "12 L/día", "Fuente del dato": "Litros medidos por el SCADA por lote", "Frecuencia": "Diaria durante el piloto", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "Pérdida de queso", "Línea base": "2 kg/día", "Meta": "1 kg/día", "Fuente del dato": "kg perdidos frente a la línea base", "Frecuencia": "Diaria durante el piloto", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "Bloques con contaminación", "Línea base": "39 bloques/mes", "Meta": "24 bloques/mes", "Fuente del dato": "Conteo de bloques no conformes por lote", "Frecuencia": "Mensual", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "Exactitud de dosificación", "Línea base": "—", "Meta": "100 % de las cargas dentro de ±1 %", "Fuente del dato": "Celdas de carga y SCADA contra pesas patrón", "Frecuencia": "Por lote", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "Variación de temperatura", "Línea base": "—", "Meta": "±0,5 °C en el rango de 32–37 °C", "Fuente del dato": "Sensor Pt1000 y SCADA", "Frecuencia": "Continua", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "Latencia y disponibilidad SCADA", "Línea base": "—", "Meta": "≤ 100 ms y ≥ 99 %", "Fuente del dato": "Histórico exportado del SCADA", "Frecuencia": "Por lote", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "No conformidades al cierre del montaje", "Línea base": "—", "Meta": "0", "Fuente del dato": "Registro de no conformidades de inspección", "Frecuencia": "Semanal en montaje", "Valor medido": "—", "Estado": "Sin datos"},
        {"KPI": "Capacitación aprobada", "Línea base": "—", "Meta": "100 % de los participantes", "Fuente del dato": "Evaluación práctica y acta firmada", "Frecuencia": "Una vez (semana 19)", "Valor medido": "—", "Estado": "Sin datos"},
    ]
    st.table(pd.DataFrame(KPIS).set_index("KPI"))
    st.markdown("""
**Cómo se relacionan los KPIs con los indicadores de control.** El EVM (SPI, CPI, SV, CV, EAC) mide si el proyecto se ejecuta dentro del plazo y el presupuesto aprobados. Los KPIs de esta pestaña miden si el sistema cumple su propósito: reducir las pérdidas de leche y de queso. Un proyecto puede cumplir plazo y costo y no cumplir los KPIs; por eso se revisan juntos en cada informe.
""")

# ----- TAB 8: FUENTES Y ACTUALIZACIÓN -----
with tab8:
    st.markdown('<div class="section-title">Cómo se incorporan los datos y con qué periodicidad se actualiza</div>', unsafe_allow_html=True)
    FUENTES = [
        {"Dato": "PV (valor planificado)", "Origen": "Línea base aprobada: Curva S del Anexo D", "Quién lo registra": "Gerente de proyecto", "Periodicidad": "Fijo; cambia solo con un cambio formal de línea base"},
        {"Dato": "EV (valor ganado)", "Origen": "% de avance validado de cada paquete de trabajo × su presupuesto. Se reconoce el 100 % solo si el entregable cumple su criterio de aceptación (sección 10.4)", "Quién lo registra": "Responsable de cada paquete; valida la gerente de proyecto", "Periodicidad": "Semanal (viernes)"},
        {"Dato": "AC (costo real)", "Origen": "Pagos y facturas efectivamente registrados: compras, licencias, nómina y contratistas", "Quién lo registra": "Gerente de proyecto", "Periodicidad": "Semanal (viernes)"},
        {"Dato": "Eventos de seguridad y TRM", "Origen": "Reporte de casi accidentes o incidentes y TRM del día de pago", "Quién lo registra": "Responsable SST y gerente de proyecto", "Periodicidad": "Inmediata (evento) y mensual (TRM)"},
        {"Dato": "KPIs del producto", "Origen": "Histórico exportado del SCADA y registros de lote del piloto", "Quién lo registra": "Ingeniero de control", "Periodicidad": "Por lote durante el piloto"},
        {"Dato": "Corte oficial de indicadores", "Origen": "SPI, CPI, SV, CV, EAC y reserva calculados con los datos acumulados", "Quién lo registra": "Gerente de proyecto", "Periodicidad": "Mensual: S5, S9, S13, S17, S22 y S26"},
    ]
    st.table(pd.DataFrame(FUENTES).set_index("Dato"))

    st.markdown('<div class="section-title">Criterio de los colores</div>', unsafe_allow_html=True)
    CRIT = [
        {"Indicador": "SPI y CPI", "Verde": "0,95 a 1,05", "Amarillo": "0,90 a menos de 0,95, o más de 1,05 (verificar el registro)", "Rojo": "Menor de 0,90"},
        {"Indicador": "SV y CV", "Verde": f"Dentro de ±{fmt_money(UMBRAL_SV_CV)} (5 % del BAC)", "Amarillo": "Por encima del umbral positivo (verificar)", "Rojo": f"Por debajo de −{fmt_money(UMBRAL_SV_CV)}"},
        {"Indicador": "EAC", "Verde": f"Entre {fmt_money(EAC_MIN_RANGO)} y {fmt_money(EAC_MAX_RANGO)} (BAC ±10 %)", "Amarillo": "Menor que el límite inferior (verificar)", "Rojo": f"Mayor que {fmt_money(EAC_MAX_RANGO)}: escalar al patrocinador"},
        {"Indicador": "Reserva disponible", "Verde": "Igual o mayor que $500.000", "Amarillo": "—", "Rojo": "Menor que $500.000 o agotada"},
    ]
    st.table(pd.DataFrame(CRIT).set_index("Indicador"))
    st.caption("Mientras no haya datos cargados, los indicadores se muestran en gris (sin datos). Un color solo aparece cuando existe un valor real registrado.")
       
        

    
