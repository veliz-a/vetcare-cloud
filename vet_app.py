import streamlit as st
import pandas as pd
from supabase import create_client, Client
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import google.generativeai as genai

# ========================
# CONFIGURACIÓN
# ========================

st.set_page_config(
    page_title="VetCare Cloud - Sistema de Monitoreo Veterinario",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .alert-high {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        border-left: 5px solid #c92a2a;
        padding: 15px;
        margin: 10px 0;
        color: white;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .alert-high strong {
        color: white;
        font-size: 1.1em;
    }
    .alert-high small {
        color: #ffe0e0;
    }
    .alert-medium {
        background: linear-gradient(135deg, #ffd93d 0%, #f9ca24 100%);
        border-left: 5px solid #f39c12;
        padding: 15px;
        margin: 10px 0;
        color: #2c3e50;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .alert-medium strong {
        color: #2c3e50;
        font-size: 1.1em;
    }
</style>
""", unsafe_allow_html=True)

# ========================
# CONEXIONES
# ========================

@st.cache_resource
def init_supabase():
    """Inicializar cliente de Supabase"""
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)

@st.cache_resource
def init_gemini():
    """Inicializar Gemini AI"""
    genai.configure(api_key=st.secrets["gemini"]["api_key"])
    return genai.GenerativeModel('gemini-2.5-flash')

supabase: Client = init_supabase()
model = init_gemini()

# ========================
# FUNCIONES DE DATOS
# ========================

@st.cache_data(ttl=300)  # Cache por 5 minutos
def get_dashboard_data():
    """Obtener datos del dashboard principal"""
    response = supabase.table("dashboard_mascotas").select("*").execute()
    return pd.DataFrame(response.data)

@st.cache_data(ttl=300)
def get_recordatorios_pendientes():
    """Obtener recordatorios pendientes"""
    response = supabase.table("recordatorios").select(
        "*, mascotas(nombre, especie, clientes(nombre, telefono))"
    ).eq("completado", False).gte(
        "fecha_programada", datetime.now().date().isoformat()
    ).order("fecha_programada").execute()
    return pd.DataFrame(response.data)

@st.cache_data(ttl=300)
def get_visitas_recientes(limit=10):
    """Obtener visitas recientes"""
    response = supabase.table("visitas").select(
        "*, mascotas(nombre, especie, clientes(nombre))"
    ).order("fecha_visita", desc=True).limit(limit).execute()
    return pd.DataFrame(response.data)

def get_historial_mascota(mascota_id):
    """Obtener historial completo de una mascota"""
    visitas = supabase.table("visitas").select("*").eq(
        "mascota_id", mascota_id
    ).order("fecha_visita", desc=True).execute()
    
    vacunas = supabase.table("vacunas").select("*").eq(
        "mascota_id", mascota_id
    ).order("fecha_aplicacion", desc=True).execute()
    
    return pd.DataFrame(visitas.data), pd.DataFrame(vacunas.data)

def generar_recomendacion_ia(mascota_info):
    """Generar recomendación personalizada con Gemini AI"""
    prompt = f"""
    Eres un asistente veterinario experto. Analiza la siguiente información de la mascota y genera 
    recomendaciones de cuidado preventivo específicas y accionables:
    
    - Nombre: {mascota_info['nombre']}
    - Especie: {mascota_info['especie']}
    - Raza: {mascota_info['raza']}
    - Edad: {mascota_info['edad_años']} años
    - Peso: {mascota_info['peso_kg']} kg
    - Última visita: {mascota_info['ultima_visita']}
    - Total de visitas: {mascota_info['total_visitas']}
    
    Proporciona:
    1. Evaluación del estado general basado en edad y visitas
    2. 3-4 recomendaciones específicas de cuidado preventivo
    3. Frecuencia recomendada de controles veterinarios
    
    Sé conciso y profesional. Máximo 200 palabras.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error al generar recomendación: {str(e)}"

# ========================
# INTERFAZ PRINCIPAL
# ========================

def main():
    # Sidebar
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/2138/2138440.png", width=100)
        st.title("🐾 VetCare Cloud")
        st.markdown("---")
        
        menu = st.radio(
            "Navegación",
            ["Dashboard General", "Gestión de Mascotas", "Recordatorios", 
             "Consulta Avanzada", "Asistente IA"]
        )
        
        st.markdown("---")
        st.info("**Última actualización:** " + datetime.now().strftime("%d/%m/%Y %H:%M"))
    
    # Contenido principal según menú
    if menu == "Dashboard General":
        dashboard_general()
    elif menu == "Gestión de Mascotas":
        gestion_mascotas()
    elif menu == "Recordatorios":
        recordatorios()
    elif menu == "Consulta Avanzada":
        consulta_avanzada()
    else:
        asistente_ia()

# ========================
# PÁGINA: DASHBOARD GENERAL
# ========================

def dashboard_general():
    st.title("Dashboard General - VetCare Cloud")
    st.markdown("Sistema integral de monitoreo de salud animal")
    
    # Cargar datos
    df = get_dashboard_data()
    recordatorios_df = get_recordatorios_pendientes()
    
    # KPIs principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Mascotas Activas",
            value=len(df),
            delta=f"+{len(df[df['total_visitas'] > 0])} con historial"
        )
    
    with col2:
        st.metric(
            label="Recordatorios Pendientes",
            value=len(recordatorios_df),
            delta="Próximos 30 días",
            delta_color="inverse"
        )
    
    with col3:
        promedio_visitas = df['total_visitas'].mean()
        st.metric(
            label="Promedio Visitas/Mascota",
            value=f"{promedio_visitas:.1f}",
            delta=f"{df['total_visitas'].std():.1f} desv. std"
        )
    
    with col4:
        especies_unicas = df['especie'].nunique()
        st.metric(
            label="Especies Atendidas",
            value=especies_unicas,
            delta=f"{df['especie'].mode()[0]} (más común)"
        )
    
    st.markdown("---")
    
    # Gráficos analíticos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribución por Especie")
        especies_count = df['especie'].value_counts()
        fig = px.pie(
            values=especies_count.values,
            names=especies_count.index,
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.subheader("Top 10 Razas Más Comunes")
        razas_count = df['raza'].value_counts().head(10)
        fig = px.bar(
            x=razas_count.values,
            y=razas_count.index,
            orientation='h',
            color=razas_count.values,
            color_continuous_scale='Viridis',
            labels={'x': 'Cantidad', 'y': 'Raza'}
        )
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, width='stretch')
    
    # Alertas de recordatorios urgentes
    st.subheader("Alertas Prioritarias")
    if len(recordatorios_df) > 0:
        recordatorios_urgentes = recordatorios_df[recordatorios_df['prioridad'] == 'Alta']
        if len(recordatorios_urgentes) > 0:
            for _, rec in recordatorios_urgentes.head(5).iterrows():
                st.markdown(f"""
                <div class="alert-high">
                    <strong>ALTA PRIORIDAD:</strong> {rec['descripcion']}<br>
                    <small>Mascota: {rec['mascotas']['nombre']} | Fecha: {rec['fecha_programada']} | Contacto: {rec['mascotas']['clientes']['telefono']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("No hay alertas de alta prioridad pendientes")
    else:
        st.info("ℹNo hay recordatorios pendientes")
    
    # Tabla de mascotas
    st.subheader("Listado de Mascotas")
    st.dataframe(
        df[['nombre', 'especie', 'raza', 'edad_años', 'dueño', 'total_visitas', 'recordatorios_pendientes']].rename(
            columns={
                'nombre': 'Nombre',
                'especie': 'Especie',
                'raza': 'Raza',
                'edad_años': 'Edad (años)',
                'dueño': 'Dueño',
                'total_visitas': 'Visitas',
                'recordatorios_pendientes': 'Recordatorios'
            }
        ),
        width='stretch',
        height=400
    )

# ========================
# PÁGINA: GESTIÓN DE MASCOTAS
# ========================

def gestion_mascotas():
    st.title("Gestión de Mascotas")

    tab1, tab2, tab3 = st.tabs(["Registrar Nueva", "Buscar/Editar", "Historial Clínico"])
    
    with tab1:
        st.subheader("Registrar Nueva Mascota")
        
        # Primero seleccionar/crear cliente
        col1, col2 = st.columns([2, 1])
        with col1:
            clientes_response = supabase.table("clientes").select("*").execute()
            clientes_df = pd.DataFrame(clientes_response.data)
            
            if len(clientes_df) > 0:
                cliente_seleccionado = st.selectbox(
                    "Seleccionar Dueño",
                    options=clientes_df['id'].tolist(),
                    format_func=lambda x: clientes_df[clientes_df['id'] == x]['nombre'].iloc[0]
                )
            else:
                st.warning("No hay clientes registrados. Registre primero un cliente.")
                cliente_seleccionado = None
        
        with col2:
            if st.button("Nuevo Cliente"):
                st.session_state['mostrar_form_cliente'] = True
        
        # Formulario de nueva mascota
        if cliente_seleccionado:
            with st.form("form_mascota"):
                col1, col2 = st.columns(2)
                
                with col1:
                    nombre = st.text_input("Nombre de la Mascota*")
                    especie = st.selectbox("Especie*", ['Perro', 'Gato', 'Ave', 'Roedor', 'Reptil', 'Otro'])
                    raza = st.text_input("Raza")
                    fecha_nacimiento = st.date_input("Fecha de Nacimiento")
                
                with col2:
                    peso = st.number_input("Peso (kg)", min_value=0.1, max_value=200.0, step=0.1)
                    sexo = st.radio("Sexo", ['M', 'H'], horizontal=True)
                    esterilizado = st.checkbox("Esterilizado/Castrado")
                    color = st.text_input("Color/Características")

                submitted = st.form_submit_button("Registrar Mascota")

                if submitted and nombre:
                    nueva_mascota = {
                        "cliente_id": cliente_seleccionado,
                        "nombre": nombre,
                        "especie": especie,
                        "raza": raza if raza else None,
                        "fecha_nacimiento": fecha_nacimiento.isoformat(),
                        "peso_kg": peso,
                        "sexo": sexo,
                        "esterilizado": esterilizado,
                        "color": color if color else None
                    }
                    
                    response = supabase.table("mascotas").insert(nueva_mascota).execute()
                    
                    if response.data:
                        st.success(f"Mascota '{nombre}' registrada exitosamente!")
                        st.cache_data.clear()
                        st.rerun()
                    else:
                        st.error("Error al registrar mascota")
    
    with tab2:
        st.subheader("Buscar y Editar Mascotas")
        
        # Búsqueda
        col1, col2 = st.columns([3, 1])
        with col1:
            busqueda = st.text_input("Buscar por nombre de mascota o dueño", "")
        with col2:
            filtro_especie = st.selectbox("Filtrar por especie", ['Todas', 'Perro', 'Gato', 'Ave', 'Roedor', 'Reptil'])
        
        df = get_dashboard_data()
        
        # Aplicar filtros
        if busqueda:
            df = df[df['nombre'].str.contains(busqueda, case=False, na=False) | 
                   df['dueño'].str.contains(busqueda, case=False, na=False)]
        
        if filtro_especie != 'Todas':
            df = df[df['especie'] == filtro_especie]
        
        # Mostrar resultados
        if len(df) > 0:
            st.dataframe(df, width='stretch')
            
            # Selector de mascota para edición
            mascota_editar = st.selectbox(
                "Seleccionar mascota para ver detalles",
                options=df['id'].tolist(),
                format_func=lambda x: f"{df[df['id']==x]['nombre'].iloc[0]} - {df[df['id']==x]['especie'].iloc[0]} ({df[df['id']==x]['dueño'].iloc[0]})"
            )
            
            if st.button("Ver Detalles Completos"):
                st.session_state['mascota_seleccionada'] = mascota_editar
        else:
            st.info("No se encontraron resultados")
    
    with tab3:
        st.subheader("Historial Clínico Detallado")
        
        df = get_dashboard_data()
        mascota_id = st.selectbox(
            "Seleccionar Mascota",
            options=df['id'].tolist(),
            format_func=lambda x: f"{df[df['id']==x]['nombre'].iloc[0]} ({df[df['id']==x]['especie'].iloc[0]})"
        )
        
        if mascota_id:
            mascota_info = df[df['id'] == mascota_id].iloc[0]
            
            # Información de la mascota
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Nombre", mascota_info['nombre'])
                st.metric("Especie/Raza", f"{mascota_info['especie']} - {mascota_info['raza']}")
            with col2:
                st.metric("Edad", f"{mascota_info['edad_años']} años")
                st.metric("Peso Actual", f"{mascota_info['peso_kg']} kg")
            with col3:
                st.metric("Total Visitas", mascota_info['total_visitas'])
                st.metric("Última Visita", mascota_info['ultima_visita'])
            
            st.markdown("---")
            
            # Historial de visitas y vacunas
            visitas_df, vacunas_df = get_historial_mascota(mascota_id)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Historial de Visitas")
                if len(visitas_df) > 0:
                    for _, visita in visitas_df.iterrows():
                        with st.expander(f"{visita['fecha_visita'][:10]} - {visita['motivo']}"):
                            st.write(f"**Diagnóstico:** {visita['diagnostico']}")
                            st.write(f"**Tratamiento:** {visita['tratamiento']}")
                            st.write(f"**Peso:** {visita['peso_actual_kg']} kg | **Temp:** {visita['temperatura_c']}°C")
                            st.write(f"**Veterinario:** {visita['veterinario']}")
                            if visita['notas']:
                                st.write(f"**Notas:** {visita['notas']}")
                else:
                    st.info("No hay visitas registradas")
            
            with col2:
                st.subheader("Historial de Vacunas")
                if len(vacunas_df) > 0:
                    for _, vacuna in vacunas_df.iterrows():
                        with st.expander(f"{vacuna['nombre_vacuna']} - {vacuna['fecha_aplicacion']}"):
                            st.write(f"**Fecha aplicación:** {vacuna['fecha_aplicacion']}")
                            if vacuna['fecha_proxima_dosis']:
                                st.write(f"**Próxima dosis:** {vacuna['fecha_proxima_dosis']}")
                            st.write(f"**Lote:** {vacuna['lote']}")
                            st.write(f"**Veterinario:** {vacuna['veterinario']}")
                else:
                    st.info("No hay vacunas registradas")

# ========================
# PÁGINA: RECORDATORIOS
# ========================

def recordatorios():
    st.title("Gestión de Recordatorios")
    
    recordatorios_df = get_recordatorios_pendientes()
    
    # Estadísticas
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Pendientes", len(recordatorios_df))
    with col2:
        alta = len(recordatorios_df[recordatorios_df['prioridad'] == 'Alta']) if len(recordatorios_df) > 0 else 0
        st.metric("Prioridad Alta", alta, delta_color="inverse")
    with col3:
        proximos_7 = len(recordatorios_df[
            pd.to_datetime(recordatorios_df['fecha_programada']) <= datetime.now() + timedelta(days=7)
        ]) if len(recordatorios_df) > 0 else 0
        st.metric("Próximos 7 días", proximos_7, delta_color="inverse")
    
    st.markdown("---")
    
    # Tabla de recordatorios
    if len(recordatorios_df) > 0:
        # Formatear datos para visualización
        display_df = pd.DataFrame({
            'Fecha': pd.to_datetime(recordatorios_df['fecha_programada']).dt.strftime('%d/%m/%Y'),
            'Mascota': recordatorios_df['mascotas'].apply(lambda x: x['nombre']),
            'Especie': recordatorios_df['mascotas'].apply(lambda x: x['especie']),
            'Tipo': recordatorios_df['tipo'],
            'Descripción': recordatorios_df['descripcion'],
            'Prioridad': recordatorios_df['prioridad'],
            'Dueño': recordatorios_df['mascotas'].apply(lambda x: x['clientes']['nombre']),
            'Teléfono': recordatorios_df['mascotas'].apply(lambda x: x['clientes']['telefono'])
        })
        
        # Mostrar tabla sin estilos personalizados (Streamlit maneja los colores automáticamente)
        st.dataframe(display_df, width='stretch', height=500)
        
        # Marcar como completado
        st.subheader("Marcar Recordatorio como Completado")
        recordatorio_completar = st.selectbox(
            "Seleccionar recordatorio",
            options=recordatorios_df['id'].tolist(),
            format_func=lambda x: f"{recordatorios_df[recordatorios_df['id']==x]['descripcion'].iloc[0]} - {recordatorios_df[recordatorios_df['id']==x]['mascotas'].iloc[0]['nombre']}"
        )
        
        if st.button("Marcar Completado"):
            response = supabase.table("recordatorios").update({
                "completado": True,
                "fecha_completado": datetime.now().isoformat()
            }).eq("id", recordatorio_completar).execute()
            
            if response.data:
                st.success("Recordatorio marcado como completado")
                st.cache_data.clear()
                st.rerun()
    else:
        st.success("¡No hay recordatorios pendientes!")

# ========================
# PÁGINA: CONSULTA AVANZADA
# ========================

def consulta_avanzada():
    st.title("Consulta Avanzada con SQL")
    st.info("Ejecute consultas personalizadas directamente sobre la base de datos")
    
    # Ejemplos de consultas
    ejemplos = {
        "Mascotas con más de 5 visitas": """
            SELECT m.nombre, m.especie, c.nombre as dueño, COUNT(v.id) as total_visitas
            FROM mascotas m
            JOIN clientes c ON m.cliente_id = c.id
            LEFT JOIN visitas v ON m.id = v.mascota_id
            GROUP BY m.id, m.nombre, m.especie, c.nombre
            HAVING COUNT(v.id) > 5
            ORDER BY total_visitas DESC
        """,
        "Mascotas que comparten el mismo nombre": """
            SELECT 
                m.nombre as nombre_mascota,
                COUNT(*) as cantidad,
                STRING_AGG(DISTINCT m.especie, ', ') as especies,
                STRING_AGG(c.nombre, ', ') as dueños
            FROM mascotas m
            JOIN clientes c ON m.cliente_id = c.id
            WHERE m.activo = TRUE
            GROUP BY m.nombre
            HAVING COUNT(*) > 1
            ORDER BY cantidad DESC, m.nombre
        """,
        "Dueños con más de 1 mascota": """
            SELECT 
                c.nombre as dueño,
                c.telefono,
                c.email,
                COUNT(m.id) as total_mascotas,
                STRING_AGG(DISTINCT m.especie, ', ') as especies,
                STRING_AGG(m.nombre, ', ') as nombres_mascotas
            FROM clientes c
            JOIN mascotas m ON c.id = m.cliente_id
            WHERE m.activo = TRUE
            GROUP BY c.id, c.nombre, c.telefono, c.email
            HAVING COUNT(m.id) > 1
            ORDER BY total_mascotas DESC
        """,
        "Vacunas próximas a vencer (30 días)": """
            SELECT m.nombre, vac.nombre_vacuna, vac.fecha_proxima_dosis, c.nombre as dueño, c.telefono
            FROM vacunas vac
            JOIN mascotas m ON vac.mascota_id = m.id
            JOIN clientes c ON m.cliente_id = c.id
            WHERE vac.fecha_proxima_dosis BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '30 days'
            ORDER BY vac.fecha_proxima_dosis
        """,
        "Estadísticas por especie": """
            SELECT 
                especie,
                COUNT(*) as total_mascotas,
                AVG(EXTRACT(YEAR FROM AGE(fecha_nacimiento))) as edad_promedio,
                AVG(peso_kg) as peso_promedio,
                SUM(CASE WHEN esterilizado THEN 1 ELSE 0 END)::FLOAT / COUNT(*) * 100 as porcentaje_esterilizado
            FROM mascotas
            WHERE activo = TRUE
            GROUP BY especie
            ORDER BY total_mascotas DESC
        """
    }
    
    consulta_ejemplo = st.selectbox("Seleccionar consulta de ejemplo", list(ejemplos.keys()))
    
    query = st.text_area(
        "Consulta SQL",
        value=ejemplos[consulta_ejemplo],
        height=200
    )
    
    if st.button("Ejecutar Consulta"):
        try:
            response = supabase.rpc('exec_raw_sql', {'query': query}).execute()
            result_df = pd.DataFrame(response.data)
            
            if len(result_df) > 0:
                st.success(f"Consulta ejecutada exitosamente. {len(result_df)} registros encontrados.")
                st.dataframe(result_df, width='stretch')
                
                # Opción de descarga
                csv = result_df.to_csv(index=False)
                st.download_button(
                    label="Descargar resultados (CSV)",
                    data=csv,
                    file_name=f"consulta_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
            else:
                st.info("La consulta no devolvió resultados")
                
        except Exception as e:
            st.error(f"Error en la consulta: {str(e)}")

# ========================
# PÁGINA: ASISTENTE IA
# ========================

def asistente_ia():
    st.title("🤖 Asistente Veterinario con IA")
    st.markdown("Generador de recomendaciones personalizadas usando Gemini AI")
    
    df = get_dashboard_data()
    
    # Selector de mascota
    mascota_id = st.selectbox(
        "Seleccionar Mascota para Análisis",
        options=df['id'].tolist(),
        format_func=lambda x: f"{df[df['id']==x]['nombre'].iloc[0]} - {df[df['id']==x]['especie'].iloc[0]} ({df[df['id']==x]['edad_años'].iloc[0]} años)"
    )
    
    if mascota_id:
        mascota_info = df[df['id'] == mascota_id].iloc[0]
        
        # Mostrar información de la mascota
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Nombre", mascota_info['nombre'])
            st.metric("Especie", mascota_info['especie'])
        with col2:
            st.metric("Raza", mascota_info['raza'])
            st.metric("Edad", f"{mascota_info['edad_años']} años")
        with col3:
            st.metric("Peso", f"{mascota_info['peso_kg']} kg")
            st.metric("Total Visitas", mascota_info['total_visitas'])
        
        st.markdown("---")
        
        if st.button("Generar Recomendaciones con IA"):
            with st.spinner("Generando análisis personalizado..."):
                recomendacion = generar_recomendacion_ia(mascota_info.to_dict())
                
                st.subheader("Recomendaciones Personalizadas")
                st.markdown(recomendacion)
                
                st.success("Análisis generado exitosamente")
                
                # Opción de guardar en notas
                if st.button("Guardar en Historial"):
                    # Aquí podrías guardar la recomendación en una tabla de notas/comentarios
                    st.info("Funcionalidad de guardado implementable según necesidades")

# ========================
# EJECUTAR APLICACIÓN
# ========================

if __name__ == "__main__":
    main()