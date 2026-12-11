import streamlit as st
import pandas as pd
import os
import urllib.parse
import unicodedata
from datetime import datetime
import streamlit.components.v1 as components

st.set_page_config(page_title="MEDIPORT - Reparto", page_icon="🚚", layout="centered")

RUTA_STORAGE = "data_ruta_activa.csv"

# --- ESTILOS VISUALES MÓVILES Y DE TARJETAS COMPACTAS ---
st.markdown("""
<style>
    .stButton>button {
        border-radius: 10px !important;
        font-weight: bold !important;
        height: 3.1em !important;
        width: 100% !important;
        font-size: 13px !important;
    }
    
    .card-detalle {
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    
    .card-er { background-color: #fff9e6; border: 1px solid #ffe599; border-left: 6px solid #f1c40f; }
    .card-en { background-color: #eef9f1; border: 1px solid #b7e4c7; border-left: 6px solid #27ae60; }
    .card-fh { background-color: #fdf2f2; border: 1px solid #f5c6cb; border-left: 6px solid #e74c3c; }
    .card-ce { background-color: #f2f2f2; border: 1px solid #d6d6d6; border-left: 6px solid #7f8c8d; }

    .card-info { font-size: 13.5px; color: #222222; margin-bottom: 4px; }
    .badge-pedido {
        background-color: #004d5a;
        color: #ffffff;
        padding: 2px 8px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 12px;
        display: inline-block;
    }
    
    .metric-box {
        background-color: #f4f6f8;
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        border: 1px solid #dcdcdc;
    }
    .metric-value { font-size: 22px; font-weight: bold; color: #004d5a; }
    .for23-header {
        background-color: #004d5a;
        color: white;
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 12px;
        text-align: center;
    }
    
    .reorder-title {
        font-size: 14px;
        font-weight: bold;
        color: #004d5a;
        margin-bottom: 6px;
    }
</style>
""", unsafe_allow_html=True)

# --- USUARIOS Y CONTRASEÑAS REGISTRADAS (EQUIPO COMPLETO) ---
USUARIOS = {
    "admin": {"pass": "mediport2026", "rol": "admin", "nombre": "Administrador Operaciones"},
    "kaique": {"pass": "1234", "rol": "conductor", "nombre": "KAIQUE CHUQUIPIONDO CARDENAS"},
    "anderson": {"pass": "1234", "rol": "conductor", "nombre": "ANDERSON TUANAMA"},
    "fernando": {"pass": "1234", "rol": "conductor", "nombre": "FERNANDO MARTÍNEZ"},
    "ronald": {"pass": "1234", "rol": "conductor", "nombre": "RONALD CAJAVILCA"},
    "jorge": {"pass": "1234", "rol": "conductor", "nombre": "JORGE RIVERA"},
    "lucia": {"pass": "1234", "rol": "conductor", "nombre": "LUCÍA ROQUE"},
    "bartolome": {"pass": "1234", "rol": "conductor", "nombre": "BARTOLOMÉ ROQUE"},
    "tono": {"pass": "1234", "rol": "conductor", "nombre": "TOÑO RIVERA"},
    "daniel": {"pass": "1234", "rol": "conductor", "nombre": "DANIEL PÉREZ"},
    "gianela": {"pass": "1234", "rol": "conductor", "nombre": "GIANELA GUTIÉRREZ"}
}

def normalizar_texto(texto):
    """Elimina tildes, espacios extra y convierte a mayúsculas para comparar nombres."""
    if not isinstance(texto, str):
        texto = str(texto)
    texto = unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('utf-8')
    return " ".join(texto.upper().split())

def coincide_conductor(nombre_excel, nombre_usuario):
    """Verifica si el conductor del Excel corresponde al usuario logeado."""
    ex = normalizar_texto(nombre_excel)
    us = normalizar_texto(nombre_usuario)
    if ex == us or us in ex or ex in us:
        return True
    palabras_us = us.split()
    return len(palabras_us) > 0 and all(p in ex.split() for p in palabras_us)

def cargar_ruta_disco():
    if os.path.exists(RUTA_STORAGE):
        try:
            df = pd.read_csv(RUTA_STORAGE, dtype=str).fillna("")
            if "Pedido" not in df.columns:
                df["Pedido"] = "-"
            return df
        except Exception:
            return None
    return None

def guardar_ruta_disco(df):
    df.to_csv(RUTA_STORAGE, index=False)

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
if "usuario_actual" not in st.session_state:
    st.session_state.usuario_actual = None

# ==========================================
# PANTALLA DE LOGIN
# ==========================================
if not st.session_state.autenticado:
    st.markdown("""
    <div class="for23-header">
        <h1 style="margin:0; font-size:26px;">MEDIPORT</h1>
        <p style="margin:5px 0 0 0; color:#83b2b8; font-size:12px;">SISTEMA MÓVIL DE LOGÍSTICA Y REPARTO</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("🔑 Iniciar Sesión")
    
    with st.form("form_login"):
        user_input = st.text_input("Usuario", placeholder="Ingresa tu usuario").strip().lower()
        pass_input = st.text_input("Contraseña", type="password", placeholder="••••••••")
        btn_login = st.form_submit_button("🚀 Ingresar", type="primary")
        
        if btn_login:
            if user_input in USUARIOS and USUARIOS[user_input]["pass"] == pass_input:
                st.session_state.autenticado = True
                st.session_state.usuario_actual = USUARIOS[user_input]
                st.success("¡Acceso correcto!")
                st.rerun()
            else:
                st.error("❌ Usuario o contraseña incorrectos.")

else:
    user_info = st.session_state.usuario_actual
    es_admin = (user_info["rol"] == "admin")
    
    st.sidebar.markdown(f"👤 **Usuario:** {user_info['nombre']}")
    st.sidebar.markdown(f"🔰 **Rol:** {user_info['rol'].upper()}")
    
    if st.sidebar.button("🔒 Cerrar Sesión"):
        st.session_state.autenticado = False
        st.session_state.usuario_actual = None
        st.rerun()
        
    st.sidebar.divider()
    
    if es_admin:
        menu = st.sidebar.radio("📌 Menú de Navegación", [
            "1. Cargar Data de Reparto", 
            "2. Mi Ruta en Campo (FOR-23)", 
            "3. Dashboard / Avance de Ruta"
        ])
    else:
        menu = st.sidebar.radio("📌 Menú Conductor", [
            "2. Mi Ruta en Campo (FOR-23)", 
            "3. Dashboard / Avance de Ruta"
        ])

    # ==========================================
    # 1. CARGA DE DATA (ADMINISTRADOR)
    # ==========================================
    if menu == "1. Cargar Data de Reparto" and es_admin:
        st.title("📁 Carga del Archivo Consolidado")
        st.info("Sube el Excel con el ruteo del día para ser compartido a los celulares.")
        
        archivo = st.file_uploader("Seleccionar Excel (.xlsx, .xls)", type=["xlsx", "xls"])
        
        if archivo is not None:
            try:
                df = pd.read_excel(archivo, dtype=str).fillna("")
                st.markdown("### 📊 Mapeo de Columnas del Excel")
                cols = df.columns.tolist()
                
                c1, c2 = st.columns(2)
                with c1:
                    col_cli = st.selectbox("Nombre del Cliente", cols, index=0)
                    col_dis = st.selectbox("Distrito / Zona", cols, index=min(1, len(cols)-1))
                    col_ped = st.selectbox("N° Pedido (202612xxxx)", cols, index=min(2, len(cols)-1))
                    col_gui = st.selectbox("N° Guía / Comprobante", cols, index=min(3, len(cols)-1))
                with c2:
                    col_cond = st.selectbox("Conductor Asignado", cols, index=min(4, len(cols)-1))
                    col_bul = st.selectbox("Bultos / Cajas", cols, index=min(5, len(cols)-1))
                    col_ubi = st.selectbox("Ubicación GPS / Dirección", cols, index=min(6, len(cols)-1))
                    
                    opciones_placa = ["[USAR PLACA POR DEFECTO: AUG-728]"] + cols
                    col_plc_sel = st.selectbox("Placa del Vehículo (Opcional)", opciones_placa, index=0)
                    
                if st.button("🚀 Publicar Rutas para el Día", type="primary"):
                    cond_serie = df[col_cond].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip().str.upper()
                    
                    if col_plc_sel == "[USAR PLACA POR DEFECTO: AUG-728]":
                        placa_serie = "AUG-728"
                    else:
                        placa_serie = df[col_plc_sel].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip().str.upper()
                        if df[col_plc_sel].nunique() == len(df):
                            placa_serie = "AUG-728"
                    
                    df_normal = pd.DataFrame({
                        "Conductor": cond_serie,
                        "Placa": placa_serie,
                        "Cliente": df[col_cli].astype(str).str.strip(),
                        "Distrito": df[col_dis].astype(str).str.strip(),
                        "Pedido": df[col_ped].astype(str).str.strip(),
                        "Guia": df[col_gui].astype(str).str.strip(),
                        "Bultos": df[col_bul].astype(str).str.strip(),
                        "Ubicacion": df[col_ubi].astype(str).str.strip(),
                        "Estado": "ER",
                        "Hora_Llegada": "",
                        "Hora_Entrega": "",
                        "Hora_Partida": "",
                        "Observaciones": "",
                        "Foto_Estado": "Sin Foto"
                    })
                    
                    guardar_ruta_disco(df_normal)
                    st.success("¡Data cargada y agrupada correctamente!")
                    st.rerun()
                    
            except Exception as e:
                st.error(f"Error al procesar el Excel: {e}")
                
        df_act = cargar_ruta_disco()
        if df_act is not None and not df_act.empty:
            num_unidades = df_act.groupby(["Placa", "Conductor"]).ngroups
            st.success(f"Carga Activa: {len(df_act)} pedidos registrados en {num_unidades} ruta(s) de vehículo.")
            
            st.markdown("#### 📊 Resumen Consolidado de Rutas Activas:")
            resumen_df = df_act.groupby(["Placa", "Conductor"]).size().reset_index(name="Cant. Pedidos")
            st.dataframe(resumen_df, use_container_width=True, hide_index=True)
            # ==========================================
    # 2. VISTA DE RUTA EN CAMPO (FOR-23 MÓVIL)
    # ==========================================
    elif menu == "2. Mi Ruta en Campo (FOR-23)":
        df_global = cargar_ruta_disco()
        
        if df_global is not None and not df_global.empty:
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")
            
            if es_admin:
                df_permitido = df_global
            else:
                mask_cond = df_global["Conductor"].apply(lambda x: coincide_conductor(x, user_info["nombre"]))
                df_permitido = df_global[mask_cond]
            
            if df_permitido.empty:
                st.warning(f"⚠️ No tienes una ruta asignada hoy para **{user_info['nombre']}**. Consulta con Operaciones.")
            else:
                df_unidades = df_permitido[["Placa", "Conductor"]].drop_duplicates()
                opciones_unidades = [f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()]
                
                if es_admin or len(opciones_unidades) > 1:
                    sel_unidad = st.selectbox("🚚 Vehículo / Ruta Seleccionada:", opciones_unidades)
                else:
                    sel_unidad = opciones_unidades[0]
                    st.info(f"🚚 **Tu Unidad Asignada:** {sel_unidad}")
                
                placa_activa, conductor_sel = sel_unidad.split(" - ", 1)
                indices_ruta = df_global[(df_global["Placa"] == placa_activa) & (df_global["Conductor"] == conductor_sel)].index.tolist()
                
                if indices_ruta:
                    conductor_nombre = df_global.loc[indices_ruta[0], "Conductor"]
                    
                    total_p = len(indices_ruta)
                    atendidos = (df_global.loc[indices_ruta, "Estado"].isin(["EN", "FH", "CE"])).sum()
                    pendientes = total_p - atendidos
                    porcentaje = int((atendidos / total_p) * 100) if total_p > 0 else 0

                    st.markdown(f"""
                    <div class="for23-header">
                        <div style="font-size:11px; color:#83b2b8; font-weight:bold;">FOR-23 · {fecha_hoy} · {placa_activa}</div>
                        <div style="font-size:18px; font-weight:bold; margin:4px 0;">{conductor_nombre}</div>
                        <div style="font-size:13px; font-weight:bold; margin-top:5px;">
                            Avance: {atendidos}/{total_p} ({porcentaje}%) · Pendientes: {pendientes}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(atendidos / total_p if total_p > 0 else 0.0)

                    # 🔄 PANEL DE REORDENAMIENTO RÁPIDO (OPCIÓN 2)
                    with st.expander("🔄 Reordenar Paradas de Ruta", expanded=False):
                        st.markdown("<div class='reorder-title'>Cambiar el orden de paradas del día:</div>", unsafe_allow_html=True)
                        st.caption("Usa ▲ o ▼ para mover la parada a la posición deseada:")
                        
                        for pos, real_idx in enumerate(indices_ruta):
                            row = df_global.loc[real_idx]
                            c_num, c_inf, c_up, c_dn = st.columns([1, 6, 1.5, 1.5])
                            with c_num:
                                st.markdown(f"<div style='font-weight:bold; margin-top:6px;'>#{pos + 1}</div>", unsafe_allow_html=True)
                            with c_inf:
                                st.markdown(f"<div style='font-size:12.5px; line-height:1.2;'><b>{row['Cliente']}</b><br><span style='color:#666;'>{row['Distrito']} · Ped: {row['Pedido']}</span></div>", unsafe_allow_html=True)
                            with c_up:
                                if pos > 0:
                                    if st.button("▲", key=f"re_up_{real_idx}"):
                                        prev_idx = indices_ruta[pos - 1]
                                        df_global.iloc[real_idx], df_global.iloc[prev_idx] = df_global.iloc[prev_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()
                            with c_dn:
                                if pos < len(indices_ruta) - 1:
                                    if st.button("▼", key=f"re_dn_{real_idx}"):
                                        next_idx = indices_ruta[pos + 1]
                                        df_global.iloc[real_idx], df_global.iloc[next_idx] = df_global.iloc[next_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()

                    with st.expander("👥 Auxiliares de Transporte y Filtro Rápido", expanded=False):
                        c_aux1, c_aux2 = st.columns(2)
                        with c_aux1:
                            aux1_val = st.text_input("Auxiliar 1", value="", key=f"aux1_{placa_activa}", placeholder="Nombre Auxiliar 1")
                        with c_aux2:
                            aux2_val = st.text_input("Auxiliar 2", value="", key=f"aux2_{placa_activa}", placeholder="Nombre Auxiliar 2")
                        
                        filtro_vista = st.radio(
                            "Mostrar paradas:",
                            ["Todas", "Solo Pendientes (ER)", "Ya Gestionadas (EN/FH/CE)"],
                            horizontal=True,
                            key=f"filtro_{placa_activa}"
                        )

                    # --- TARJETAS COMPACTAS DESPLEGABLES ---
                    iconos_estado = {
                        "ER": "🟡 ER",
                        "EN": "🟢 EN",
                        "FH": "🔴 FH",
                        "CE": "⚪ CE"
                    }
                    
                    primera_pendiente_abierta = False

                    for pos, real_idx in enumerate(indices_ruta):
                        row = df_global.loc[real_idx]
                        num_item = pos + 1
                        estado_cod = str(row['Estado']).upper()
                        
                        if filtro_vista == "Solo Pendientes (ER)" and estado_cod != "ER":
                            continue
                        if filtro_vista == "Ya Gestionadas (EN/FH/CE)" and estado_cod == "ER":
                            continue

                        cliente = str(row['Cliente'])
                        distrito = str(row['Distrito'])
                        pedido = str(row['Pedido']) if str(row['Pedido']).strip() else "-"
                        guia = str(row['Guia'])
                        bultos = str(row['Bultos'])
                        ubi_url = str(row['Ubicacion'])
                        
                        badge_st = iconos_estado.get(estado_cod, "🟡 ER")
                        hora_resumen = f" · ⏱️ {row['Hora_Entrega']}" if row['Hora_Entrega'] else ""
                        
                        titulo_compacto = f"#{num_item} | {badge_st} | {cliente} ({distrito}) · Ped: {pedido} · Guía: {guia}{hora_resumen}"
                        
                        expandir_tarjeta = False
                        if estado_cod == "ER" and not primera_pendiente_abierta:
                            expandir_tarjeta = True
                            primera_pendiente_abierta = True

                        with st.expander(titulo_compacto, expanded=expandir_tarjeta):
                            card_class = f"card-{estado_cod.lower()}" if estado_cod.lower() in ["er", "en", "fh", "ce"] else "card-er"
                            
                            st.markdown(f"""
                            <div class="card-detalle {card_class}">
                                <div class="card-info"><span class="badge-pedido">📦 PEDIDO: {pedido}</span> &nbsp; 📄 <b>Guía:</b> {guia}</div>
                                <div class="card-info">🏥 <b>Cliente:</b> {cliente}</div>
                                <div class="card-info">📍 <b>Distrito:</b> {distrito} | 🗳️ <b>Bultos:</b> {bultos}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if "http" in ubi_url.lower():
                                st.markdown(f"🗺️ [**Abrir ubicación en GPS / Google Maps**]({ubi_url})")

                            c_h1, c_h2 = st.columns(2)
                            with c_h1:
                                key_hl = f"txt_hl_{real_idx}"
                                hl_val = str(row["Hora_Llegada"])
                                
                                if st.button("⏱️ REGISTRAR HORA DE LLEGADA", key=f"btn_hl_{real_idx}"):
                                    hora_actual = datetime.now().strftime("%H:%M")
                                    df_global.at[real_idx, "Hora_Llegada"] = hora_actual
                                    st.session_state[key_hl] = hora_actual
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                
                                input_hl = st.text_input("Hora de Llegada", value=hl_val, key=key_hl, label_visibility="collapsed", placeholder="Llegada HH:MM")
                                if input_hl != hl_val:
                                    df_global.at[real_idx, "Hora_Llegada"] = input_hl
                                    guardar_ruta_disco(df_global)

                            with c_h2:
                                key_he = f"txt_he_{real_idx}"
                                he_val = str(row["Hora_Entrega"])
                                
                                if st.button("✅ REGISTRAR HORA DE SALIDA", key=f"btn_he_{real_idx}"):
                                    hora_actual = datetime.now().strftime("%H:%M")
                                    df_global.at[real_idx, "Hora_Entrega"] = hora_actual
                                    df_global.at[real_idx, "Hora_Partida"] = hora_actual
                                    df_global.at[real_idx, "Estado"] = "EN"
                                    st.session_state[key_he] = hora_actual
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                    
                                input_he = st.text_input("Hora de Salida", value=he_val, key=key_he, label_visibility="collapsed", placeholder="Salida HH:MM")
                                if input_he != he_val:
                                    df_global.at[real_idx, "Hora_Entrega"] = input_he
                                    df_global.at[real_idx, "Hora_Partida"] = input_he
                                    guardar_ruta_disco(df_global)

                            c_est, c_up, c_dn = st.columns([2, 1, 1])
                            with c_est:
                                opciones = ["ER (En Ruta)", "EN (Entregado)", "FH (Fuera de Hora)", "CE (Cerrado)"]
                                map_idx = {"ER": 0, "EN": 1, "FH": 2, "CE": 3}
                                curr_st_idx = map_idx.get(estado_cod, 0)
                                
                                st_sel = st.selectbox("Estado", opciones, index=curr_st_idx, key=f"st_{real_idx}")
                                cod_st = st_sel.split(" ")[0]
                                if cod_st != estado_cod:
                                    df_global.at[real_idx, "Estado"] = cod_st
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                    
                            with c_up:
                                if pos > 0:
                                    if st.button("▲ Subir", key=f"up_{real_idx}"):
                                        prev_idx = indices_ruta[pos - 1]
                                        df_global.iloc[real_idx], df_global.iloc[prev_idx] = df_global.iloc[prev_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()
                            with c_dn:
                                if pos < len(indices_ruta) - 1:
                                    if st.button("▼ Bajar", key=f"dn_{real_idx}"):
                                        next_idx = indices_ruta[pos + 1]
                                        df_global.iloc[real_idx], df_global.iloc[next_idx] = df_global.iloc[next_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()

                            obs_val = str(row["Observaciones"]) if pd.notna(row["Observaciones"]) else ""
                            txt_obs = st.text_input("Observación", value=obs_val, key=f"obs_{real_idx}", placeholder="Escribir observación (ej. Sello conforme, cerrado, etc.)...")
                            if txt_obs != obs_val:
                                df_global.at[real_idx, "Observaciones"] = txt_obs
                                guardar_ruta_disco(df_global)

                            hora_lleg_wsp = row['Hora_Llegada'] if row['Hora_Llegada'] else "-"
                            hora_sal_wsp = row['Hora_Entrega'] if row['Hora_Entrega'] else datetime.now().strftime("%H:%M")
                            mensaje_texto = (
                                f"🚚 *EVIDENCIA DE REPARTO - MEDIPORT*\n\n"
                                f"🔢 *Pedido:* {pedido}\n"
                                f"📄 *Guía:* {guia}\n"
                                f"📌 *Cliente:* {cliente}\n"
                                f"📍 *Distrito:* {distrito}\n"
                                f"📦 *Bultos:* {bultos}\n"
                                f"⏱️ *Hora Llegada:* {hora_lleg_wsp}\n"
                                f"🏁 *Hora Salida:* {hora_sal_wsp}\n"
                                f"✅ *Estado:* {cod_st}"
                            )
                            if txt_obs.strip():
                                mensaje_texto += f"\n📝 *Obs:* {txt_obs.strip()}"

                            mensaje_encoded = urllib.parse.quote(mensaje_texto)
                            url_whatsapp = f"https://api.whatsapp.com/send?text={mensaje_encoded}"
                            
                            st.markdown(
                                f"""
                                <a href="{url_whatsapp}" target="_blank" style="text-decoration: none;">
                                    <div style="
                                        background-color: #25D366;
                                        color: white;
                                        text-align: center;
                                        padding: 10px;
                                        border-radius: 8px;
                                        font-weight: bold;
                                        margin-top: 6px;
                                        font-size: 13.5px;">
                                        📲 Enviar Reporte a WhatsApp
                                    </div>
                                </a>
                                """,
                                unsafe_allow_html=True
                            )

                    # BOTÓN DE FINALIZAR RUTA E IMPRESIÓN OFICIAL FOR-23
                    st.markdown("---")
                    if st.button("🏁 FINALIZAR RUTA Y GENERAR FOR-23 OFICIAL", type="primary", use_container_width=True):
                        st.session_state[f"mostrar_impresion_{placa_activa}"] = True

                    if st.session_state.get(f"mostrar_impresion_{placa_activa}", False):
                        st.success("¡Ruta finalizada! A continuación se presenta la vista de impresión del FOR-23:")
                        
                        filas_html = ""
                        for pos, real_idx in enumerate(indices_ruta):
                            r = df_global.loc[real_idx]
                            obs_txt = str(r['Observaciones']) if r['Observaciones'] else (r['Estado'] if r['Estado'] != "ER" else "")
                            ped_txt = str(r['Pedido']) if str(r['Pedido']).strip() else "-"
                            filas_html += f"""
                            <tr>
                              <td>{fecha_hoy}</td>
                              <td>TDA-08{pos+1:02d}</td>
                              <td>{ped_txt}</td>
                              <td>{r['Guia']}</td>
                              <td>{r['Bultos']}</td>
                              <td>PF</td>
                              <td>15 - 25 °C</td>
                              <td>NO</td>
                              <td>-</td>
                              <td>{r['Distrito']}</td>
                              <td>08:00</td>
                              <td>{r['Hora_Llegada']}</td>
                              <td>10</td>
                              <td>{r['Hora_Entrega']}</td>
                              <td>{obs_txt}</td>
                              <td>V°B°</td>
                            </tr>
                            """
                            
                        html_for23 = f"""
                        <!DOCTYPE html><html><head><meta charset="UTF-8">
                        <style>
                            body {{ font-family: Arial, sans-serif; font-size: 8pt; color: #000; margin: 0; padding: 10px; }}
                            table {{ width: 100%; border-collapse: collapse; margin-bottom: 5px; table-layout: fixed; }}
                            td, th {{ border: 1px solid #000; padding: 3px 2px; text-align: center; font-size: 6.5pt; word-wrap: break-word; }}
                            th {{ background-color: #f2f2f2; font-weight: bold; }}
                            .header-title {{ font-size: 10pt; font-weight: bold; text-align: center; }}
                            .meta-td {{ text-align: left; font-size: 8pt; font-weight: bold; padding: 4px; }}
                            .leyenda {{ border: 1px solid #000; padding: 4px; font-size: 7pt; font-weight: bold; margin: 5px 0; }}
                            .btn-print {{ background-color: #004d5a; color: white; border: none; padding: 10px 18px; font-weight: bold; border-radius: 6px; cursor: pointer; margin-bottom: 10px; width: 100%; font-size: 11pt; }}
                            @media print {{ .btn-print {{ display: none; }} }}
                        </style>
                        </head><body>
                        <button class="btn-print" onclick="window.print()">🖨️ IMPRIMIR HOJA DE RUTA FOR-23 (PDF)</button>

                        <table>
                          <tr>
                            <td style="width:25%; font-weight:bold; font-size:9pt;">MEDIPORT-TDA</td>
                            <td style="width:50%;" class="header-title">PLANIFICACION Y REGISTRO DE HOJA DE RUTA</td>
                            <td style="width:25%; text-align:left; font-size:7pt;">Código: FOR-23<br>Versión/Revisión: 01.2<br>Fecha: 15-12-2025</td>
                          </tr>
                        </table>

                        <table>
                          <tr>
                            <td class="meta-td" style="width:60%;">CONDUCTOR SUPERVISOR: {conductor_nombre}</td>
                            <td class="meta-td" style="width:40%;">PLACA DEL VEHICULO: {placa_activa}</td>
                          </tr>
                          <tr>
                            <td class="meta-td">AUXILIAR DE TRANSPORTE 1: {aux1_val}</td>
                            <td class="meta-td">AUXILIAR DE TRANSPORTE 2: {aux2_val}</td>
                          </tr>
                        </table>

                        <table>
                          <thead>
                            <tr>
                              <th colspan="10">PLANIFICACION DE LA HOJA DE RUTA</th>
                              <th colspan="6">REGISTRO DE LA HOJA DE RUTA</th>
                            </tr>
                            <tr>
                              <th style="width:6%;">FECHA</th>
                              <th style="width:6%;">GR. TDA</th>
                              <th style="width:8%;">PEDIDO</th>
                              <th style="width:7%;">GR. CLIENTE</th>
                              <th style="width:5%;">BULTOS</th>
                              <th style="width:5%;">TIPO PROD.</th>
                              <th style="width:9%;">TEMP. (°C)</th>
                              <th style="width:6%;">EMBALAJE</th>
                              <th style="width:6%;">TIEMPO EMB.</th>
                              <th style="width:8%;">DISTRITO</th>
                              <th style="width:6%;">H. SALIDA</th>
                              <th style="width:6%;">H. LLEGADA</th>
                              <th style="width:5%;">ESPERA</th>
                              <th style="width:6%;">H. PARTIDA</th>
                              <th style="width:11%;">OBSERVACIONES</th>
                              <th style="width:4%;">V°B°</th>
                            </tr>
                          </thead>
                          <tbody>
                            {filas_html}
                          </tbody>
                        </table>

                        <div class="leyenda">
                            LEYENDA: PF:PRODUCTO FARMACEUTICO / DM: DISPOSITIVO MEDICO / PS: PRODUCTO SANITARIO / OTR: OTROS
                        </div>

                        <table style="margin-top:15px;">
                          <tr>
                            <td style="height:35px; vertical-align:bottom;"><b>CONDUCTOR SUPERVISOR</b></td>
                            <td style="height:35px; vertical-align:bottom;"><b>AUXILIAR DE TRANSPORTE 1</b></td>
                            <td style="height:35px; vertical-align:bottom;"><b>AUXILIAR DE TRANSPORTE 2</b></td>
                          </tr>
                        </table>
                        </body></html>
                        """
                        
                        components.html(html_for23, height=650, scrolling=True)
        else:
            st.warning("⚠️ No hay una ruta activa en el sistema. El administrador debe cargar el Excel.")

    # ==========================================
    # 3. DASHBOARD / ESTADO DE LA RUTA
    # ==========================================
    elif menu == "3. Dashboard / Avance de Ruta":
        st.title("📊 Resumen y Porcentaje de Ruta")
        
        df_global = cargar_ruta_disco()
        if df_global is not None and not df_global.empty:
            if es_admin:
                df_permitido = df_global
            else:
                mask_cond = df_global["Conductor"].apply(lambda x: coincide_conductor(x, user_info["nombre"]))
                df_permitido = df_global[mask_cond]
            
            if df_permitido.empty:
                st.warning(f"⚠️ No hay guías asignadas hoy para **{user_info['nombre']}**.")
            else:
                df_unidades = df_permitido[["Placa", "Conductor"]].drop_duplicates()
                opcion_todas = "🌐 TODAS LAS RUTAS (Consolidado General de Flota)"
                
                if es_admin:
                    opciones_unidades = [opcion_todas] + [
                        f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()
                    ]
                    sel_unidad_dash = st.selectbox("Seleccionar Vista o Vehículo a Monitorear:", opciones_unidades)
                else:
                    opciones_unidades = [f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()]
                    if len(opciones_unidades) > 1:
                        sel_unidad_dash = st.selectbox("Seleccionar Vehículo:", opciones_unidades)
                    else:
                        sel_unidad_dash = opciones_unidades[0]
                        st.info(f"🚚 **Monitoreando tu Ruta:** {sel_unidad_dash}")
                
                if sel_unidad_dash == opcion_todas:
                    df_dash = df_permitido.copy()
                    titulo_avance = "Avance Global de Flota"
                else:
                    placa_dash, cond_dash = sel_unidad_dash.split(" - ", 1)
                    df_dash = df_permitido[
                        (df_permitido["Placa"] == placa_dash) & (df_permitido["Conductor"] == cond_dash)
                    ].copy()
                    titulo_avance = f"Avance de Ruta ({placa_dash})"
                
                total_pedidos = len(df_dash)
                cant_en = (df_dash["Estado"] == "EN").sum()
                cant_er = (df_dash["Estado"] == "ER").sum()
                cant_fh = (df_dash["Estado"] == "FH").sum()
                cant_ce = (df_dash["Estado"] == "CE").sum()
                
                cant_gestionados = cant_en + cant_fh + cant_ce
                porcentaje_avance = int((cant_gestionados / total_pedidos) * 100) if total_pedidos > 0 else 0
                
                pct_en = round((cant_en / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_er = round((cant_er / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_fh = round((cant_fh / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_ce = round((cant_ce / total_pedidos) * 100, 1) if total_pedidos > 0 else 0

                st.markdown(f"### {titulo_avance}: **{porcentaje_avance}% Completado** ({cant_gestionados} de {total_pedidos})")
                st.progress(porcentaje_avance / 100)
                
                st.divider()
                
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.markdown(f"""<div class="metric-box"><div style="color:#27ae60;" class="metric-value">{cant_en}</div><div style="font-size:12px;"><b>ENTREGADOS (EN)</b><br>{pct_en}%</div></div>""", unsafe_allow_html=True)
                with m2:
                    st.markdown(f"""<div class="metric-box"><div style="color:#f1c40f;" class="metric-value">{cant_er}</div><div style="font-size:12px;"><b>EN RUTA (ER)</b><br>{pct_er}%</div></div>""", unsafe_allow_html=True)
                with m3:
                    st.markdown(f"""<div class="metric-box"><div style="color:#e74c3c;" class="metric-value">{cant_fh}</div><div style="font-size:12px;"><b>FUERA HORA (FH)</b><br>{pct_fh}%</div></div>""", unsafe_allow_html=True)
                with m4:
                    st.markdown(f"""<div class="metric-box"><div style="color:#7f8c8d;" class="metric-value">{cant_ce}</div><div style="font-size:12px;"><b>CERRADOS (CE)</b><br>{pct_ce}%</div></div>""", unsafe_allow_html=True)

                if sel_unidad_dash == opcion_todas and es_admin:
                    st.divider()
                    st.markdown("### 🚚 Avance por Vehículo / Conductor:")
                    resumen_rutas = []
                    for (placa, conductor), grupo in df_permitido.groupby(["Placa", "Conductor"], sort=False):
                        tot = len(grupo)
                        en = (grupo["Estado"] == "EN").sum()
                        er = (grupo["Estado"] == "ER").sum()
                        fh = (grupo["Estado"] == "FH").sum()
                        ce = (grupo["Estado"] == "CE").sum()
                        gest = en + fh + ce
                        pct = f"{int((gest / tot) * 100)}%" if tot > 0 else "0%"
                        resumen_rutas.append({
                            "Placa": placa,
                            "Conductor": conductor,
                            "Total": tot,
                            "EN": en,
                            "ER": er,
                            "FH": fh,
                            "CE": ce,
                            "% Avance": pct
                        })
                    st.dataframe(pd.DataFrame(resumen_rutas), use_container_width=True, hide_index=True)

                st.divider()
                st.markdown("### 📋 Detalle Consolidado de Pedidos y Guías:")
                
                busqueda = st.text_input("🔍 Buscar pedido (202612...), guía, cliente o distrito:", placeholder="Ej: 2026120451, 50594, Clínica...")
                if busqueda.strip():
                    q = busqueda.strip().lower()
                    mask = (
                        df_dash["Pedido"].str.lower().str.contains(q, na=False) |
                        df_dash["Guia"].str.lower().str.contains(q, na=False) |
                        df_dash["Cliente"].str.lower().str.contains(q, na=False) |
                        df_dash["Distrito"].str.lower().str.contains(q, na=False)
                    )
                    df_mostrar = df_dash[mask]
                else:
                    df_mostrar = df_dash

                columnas_detalle = ["Placa", "Conductor", "Pedido", "Guia", "Cliente", "Distrito", "Estado", "Hora_Llegada", "Hora_Entrega", "Observaciones"]
                if sel_unidad_dash != opcion_todas:
                    columnas_detalle = ["Pedido", "Guia", "Cliente", "Distrito", "Estado", "Hora_Llegada", "Hora_Entrega", "Observaciones"]

                st.dataframe(df_mostrar[columnas_detalle], use_container_width=True, hide_index=True)
            
        else:
            st.warning("⚠️ No hay datos cargados actualmente.")# ==========================================
    # 2. VISTA DE RUTA EN CAMPO (FOR-23 MÓVIL)
    # ==========================================
    elif menu == "2. Mi Ruta en Campo (FOR-23)":
        df_global = cargar_ruta_disco()
        
        if df_global is not None and not df_global.empty:
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")
            
            if es_admin:
                df_permitido = df_global
            else:
                mask_cond = df_global["Conductor"].apply(lambda x: coincide_conductor(x, user_info["nombre"]))
                df_permitido = df_global[mask_cond]
            
            if df_permitido.empty:
                st.warning(f"⚠️ No tienes una ruta asignada hoy para **{user_info['nombre']}**. Consulta con Operaciones.")
            else:
                df_unidades = df_permitido[["Placa", "Conductor"]].drop_duplicates()
                opciones_unidades = [f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()]
                
                if es_admin or len(opciones_unidades) > 1:
                    sel_unidad = st.selectbox("🚚 Vehículo / Ruta Seleccionada:", opciones_unidades)
                else:
                    sel_unidad = opciones_unidades[0]
                    st.info(f"🚚 **Tu Unidad Asignada:** {sel_unidad}")
                
                placa_activa, conductor_sel = sel_unidad.split(" - ", 1)
                indices_ruta = df_global[(df_global["Placa"] == placa_activa) & (df_global["Conductor"] == conductor_sel)].index.tolist()
                
                if indices_ruta:
                    conductor_nombre = df_global.loc[indices_ruta[0], "Conductor"]
                    
                    total_p = len(indices_ruta)
                    atendidos = (df_global.loc[indices_ruta, "Estado"].isin(["EN", "FH", "CE"])).sum()
                    pendientes = total_p - atendidos
                    porcentaje = int((atendidos / total_p) * 100) if total_p > 0 else 0

                    st.markdown(f"""
                    <div class="for23-header">
                        <div style="font-size:11px; color:#83b2b8; font-weight:bold;">FOR-23 · {fecha_hoy} · {placa_activa}</div>
                        <div style="font-size:18px; font-weight:bold; margin:4px 0;">{conductor_nombre}</div>
                        <div style="font-size:13px; font-weight:bold; margin-top:5px;">
                            Avance: {atendidos}/{total_p} ({porcentaje}%) · Pendientes: {pendientes}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(atendidos / total_p if total_p > 0 else 0.0)

                    # 🔄 PANEL DE REORDENAMIENTO RÁPIDO (OPCIÓN 2)
                    with st.expander("🔄 Reordenar Paradas de Ruta", expanded=False):
                        st.markdown("<div class='reorder-title'>Cambiar el orden de paradas del día:</div>", unsafe_allow_html=True)
                        st.caption("Usa ▲ o ▼ para mover la parada a la posición deseada:")
                        
                        for pos, real_idx in enumerate(indices_ruta):
                            row = df_global.loc[real_idx]
                            c_num, c_inf, c_up, c_dn = st.columns([1, 6, 1.5, 1.5])
                            with c_num:
                                st.markdown(f"<div style='font-weight:bold; margin-top:6px;'>#{pos + 1}</div>", unsafe_allow_html=True)
                            with c_inf:
                                st.markdown(f"<div style='font-size:12.5px; line-height:1.2;'><b>{row['Cliente']}</b><br><span style='color:#666;'>{row['Distrito']} · Ped: {row['Pedido']}</span></div>", unsafe_allow_html=True)
                            with c_up:
                                if pos > 0:
                                    if st.button("▲", key=f"re_up_{real_idx}"):
                                        prev_idx = indices_ruta[pos - 1]
                                        df_global.iloc[real_idx], df_global.iloc[prev_idx] = df_global.iloc[prev_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()
                            with c_dn:
                                if pos < len(indices_ruta) - 1:
                                    if st.button("▼", key=f"re_dn_{real_idx}"):
                                        next_idx = indices_ruta[pos + 1]
                                        df_global.iloc[real_idx], df_global.iloc[next_idx] = df_global.iloc[next_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()

                    with st.expander("👥 Auxiliares de Transporte y Filtro Rápido", expanded=False):
                        c_aux1, c_aux2 = st.columns(2)
                        with c_aux1:
                            aux1_val = st.text_input("Auxiliar 1", value="", key=f"aux1_{placa_activa}", placeholder="Nombre Auxiliar 1")
                        with c_aux2:
                            aux2_val = st.text_input("Auxiliar 2", value="", key=f"aux2_{placa_activa}", placeholder="Nombre Auxiliar 2")
                        
                        filtro_vista = st.radio(
                            "Mostrar paradas:",
                            ["Todas", "Solo Pendientes (ER)", "Ya Gestionadas (EN/FH/CE)"],
                            horizontal=True,
                            key=f"filtro_{placa_activa}"
                        )

                    # --- TARJETAS COMPACTAS DESPLEGABLES ---
                    iconos_estado = {
                        "ER": "🟡 ER",
                        "EN": "🟢 EN",
                        "FH": "🔴 FH",
                        "CE": "⚪ CE"
                    }
                    
                    primera_pendiente_abierta = False

                    for pos, real_idx in enumerate(indices_ruta):
                        row = df_global.loc[real_idx]
                        num_item = pos + 1
                        estado_cod = str(row['Estado']).upper()
                        
                        if filtro_vista == "Solo Pendientes (ER)" and estado_cod != "ER":
                            continue
                        if filtro_vista == "Ya Gestionadas (EN/FH/CE)" and estado_cod == "ER":
                            continue

                        cliente = str(row['Cliente'])
                        distrito = str(row['Distrito'])
                        pedido = str(row['Pedido']) if str(row['Pedido']).strip() else "-"
                        guia = str(row['Guia'])
                        bultos = str(row['Bultos'])
                        ubi_url = str(row['Ubicacion'])
                        
                        badge_st = iconos_estado.get(estado_cod, "🟡 ER")
                        hora_resumen = f" · ⏱️ {row['Hora_Entrega']}" if row['Hora_Entrega'] else ""
                        
                        titulo_compacto = f"#{num_item} | {badge_st} | {cliente} ({distrito}) · Ped: {pedido} · Guía: {guia}{hora_resumen}"
                        
                        expandir_tarjeta = False
                        if estado_cod == "ER" and not primera_pendiente_abierta:
                            expandir_tarjeta = True
                            primera_pendiente_abierta = True

                        with st.expander(titulo_compacto, expanded=expandir_tarjeta):
                            card_class = f"card-{estado_cod.lower()}" if estado_cod.lower() in ["er", "en", "fh", "ce"] else "card-er"
                            
                            st.markdown(f"""
                            <div class="card-detalle {card_class}">
                                <div class="card-info"><span class="badge-pedido">📦 PEDIDO: {pedido}</span> &nbsp; 📄 <b>Guía:</b> {guia}</div>
                                <div class="card-info">🏥 <b>Cliente:</b> {cliente}</div>
                                <div class="card-info">📍 <b>Distrito:</b> {distrito} | 🗳️ <b>Bultos:</b> {bultos}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if "http" in ubi_url.lower():
                                st.markdown(f"🗺️ [**Abrir ubicación en GPS / Google Maps**]({ubi_url})")

                            c_h1, c_h2 = st.columns(2)
                            with c_h1:
                                key_hl = f"txt_hl_{real_idx}"
                                hl_val = str(row["Hora_Llegada"])
                                
                                if st.button("⏱️ REGISTRAR HORA DE LLEGADA", key=f"btn_hl_{real_idx}"):
                                    hora_actual = datetime.now().strftime("%H:%M")
                                    df_global.at[real_idx, "Hora_Llegada"] = hora_actual
                                    st.session_state[key_hl] = hora_actual
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                
                                input_hl = st.text_input("Hora de Llegada", value=hl_val, key=key_hl, label_visibility="collapsed", placeholder="Llegada HH:MM")
                                if input_hl != hl_val:
                                    df_global.at[real_idx, "Hora_Llegada"] = input_hl
                                    guardar_ruta_disco(df_global)

                            with c_h2:
                                key_he = f"txt_he_{real_idx}"
                                he_val = str(row["Hora_Entrega"])
                                
                                if st.button("✅ REGISTRAR HORA DE SALIDA", key=f"btn_he_{real_idx}"):
                                    hora_actual = datetime.now().strftime("%H:%M")
                                    df_global.at[real_idx, "Hora_Entrega"] = hora_actual
                                    df_global.at[real_idx, "Hora_Partida"] = hora_actual
                                    df_global.at[real_idx, "Estado"] = "EN"
                                    st.session_state[key_he] = hora_actual
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                    
                                input_he = st.text_input("Hora de Salida", value=he_val, key=key_he, label_visibility="collapsed", placeholder="Salida HH:MM")
                                if input_he != he_val:
                                    df_global.at[real_idx, "Hora_Entrega"] = input_he
                                    df_global.at[real_idx, "Hora_Partida"] = input_he
                                    guardar_ruta_disco(df_global)

                            c_est, c_up, c_dn = st.columns([2, 1, 1])
                            with c_est:
                                opciones = ["ER (En Ruta)", "EN (Entregado)", "FH (Fuera de Hora)", "CE (Cerrado)"]
                                map_idx = {"ER": 0, "EN": 1, "FH": 2, "CE": 3}
                                curr_st_idx = map_idx.get(estado_cod, 0)
                                
                                st_sel = st.selectbox("Estado", opciones, index=curr_st_idx, key=f"st_{real_idx}")
                                cod_st = st_sel.split(" ")[0]
                                if cod_st != estado_cod:
                                    df_global.at[real_idx, "Estado"] = cod_st
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                    
                            with c_up:
                                if pos > 0:
                                    if st.button("▲ Subir", key=f"up_{real_idx}"):
                                        prev_idx = indices_ruta[pos - 1]
                                        df_global.iloc[real_idx], df_global.iloc[prev_idx] = df_global.iloc[prev_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()
                            with c_dn:
                                if pos < len(indices_ruta) - 1:
                                    if st.button("▼ Bajar", key=f"dn_{real_idx}"):
                                        next_idx = indices_ruta[pos + 1]
                                        df_global.iloc[real_idx], df_global.iloc[next_idx] = df_global.iloc[next_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()

                            obs_val = str(row["Observaciones"]) if pd.notna(row["Observaciones"]) else ""
                            txt_obs = st.text_input("Observación", value=obs_val, key=f"obs_{real_idx}", placeholder="Escribir observación (ej. Sello conforme, cerrado, etc.)...")
                            if txt_obs != obs_val:
                                df_global.at[real_idx, "Observaciones"] = txt_obs
                                guardar_ruta_disco(df_global)

                            hora_lleg_wsp = row['Hora_Llegada'] if row['Hora_Llegada'] else "-"
                            hora_sal_wsp = row['Hora_Entrega'] if row['Hora_Entrega'] else datetime.now().strftime("%H:%M")
                            mensaje_texto = (
                                f"🚚 *EVIDENCIA DE REPARTO - MEDIPORT*\n\n"
                                f"🔢 *Pedido:* {pedido}\n"
                                f"📄 *Guía:* {guia}\n"
                                f"📌 *Cliente:* {cliente}\n"
                                f"📍 *Distrito:* {distrito}\n"
                                f"📦 *Bultos:* {bultos}\n"
                                f"⏱️ *Hora Llegada:* {hora_lleg_wsp}\n"
                                f"🏁 *Hora Salida:* {hora_sal_wsp}\n"
                                f"✅ *Estado:* {cod_st}"
                            )
                            if txt_obs.strip():
                                mensaje_texto += f"\n📝 *Obs:* {txt_obs.strip()}"

                            mensaje_encoded = urllib.parse.quote(mensaje_texto)
                            url_whatsapp = f"https://api.whatsapp.com/send?text={mensaje_encoded}"
                            
                            st.markdown(
                                f"""
                                <a href="{url_whatsapp}" target="_blank" style="text-decoration: none;">
                                    <div style="
                                        background-color: #25D366;
                                        color: white;
                                        text-align: center;
                                        padding: 10px;
                                        border-radius: 8px;
                                        font-weight: bold;
                                        margin-top: 6px;
                                        font-size: 13.5px;">
                                        📲 Enviar Reporte a WhatsApp
                                    </div>
                                </a>
                                """,
                                unsafe_allow_html=True
                            )

                    # BOTÓN DE FINALIZAR RUTA E IMPRESIÓN OFICIAL FOR-23
                    st.markdown("---")
                    if st.button("🏁 FINALIZAR RUTA Y GENERAR FOR-23 OFICIAL", type="primary", use_container_width=True):
                        st.session_state[f"mostrar_impresion_{placa_activa}"] = True

                    if st.session_state.get(f"mostrar_impresion_{placa_activa}", False):
                        st.success("¡Ruta finalizada! A continuación se presenta la vista de impresión del FOR-23:")
                        
                        filas_html = ""
                        for pos, real_idx in enumerate(indices_ruta):
                            r = df_global.loc[real_idx]
                            obs_txt = str(r['Observaciones']) if r['Observaciones'] else (r['Estado'] if r['Estado'] != "ER" else "")
                            ped_txt = str(r['Pedido']) if str(r['Pedido']).strip() else "-"
                            filas_html += f"""
                            <tr>
                              <td>{fecha_hoy}</td>
                              <td>TDA-08{pos+1:02d}</td>
                              <td>{ped_txt}</td>
                              <td>{r['Guia']}</td>
                              <td>{r['Bultos']}</td>
                              <td>PF</td>
                              <td>15 - 25 °C</td>
                              <td>NO</td>
                              <td>-</td>
                              <td>{r['Distrito']}</td>
                              <td>08:00</td>
                              <td>{r['Hora_Llegada']}</td>
                              <td>10</td>
                              <td>{r['Hora_Entrega']}</td>
                              <td>{obs_txt}</td>
                              <td>V°B°</td>
                            </tr>
                            """
                            
                        html_for23 = f"""
                        <!DOCTYPE html><html><head><meta charset="UTF-8">
                        <style>
                            body {{ font-family: Arial, sans-serif; font-size: 8pt; color: #000; margin: 0; padding: 10px; }}
                            table {{ width: 100%; border-collapse: collapse; margin-bottom: 5px; table-layout: fixed; }}
                            td, th {{ border: 1px solid #000; padding: 3px 2px; text-align: center; font-size: 6.5pt; word-wrap: break-word; }}
                            th {{ background-color: #f2f2f2; font-weight: bold; }}
                            .header-title {{ font-size: 10pt; font-weight: bold; text-align: center; }}
                            .meta-td {{ text-align: left; font-size: 8pt; font-weight: bold; padding: 4px; }}
                            .leyenda {{ border: 1px solid #000; padding: 4px; font-size: 7pt; font-weight: bold; margin: 5px 0; }}
                            .btn-print {{ background-color: #004d5a; color: white; border: none; padding: 10px 18px; font-weight: bold; border-radius: 6px; cursor: pointer; margin-bottom: 10px; width: 100%; font-size: 11pt; }}
                            @media print {{ .btn-print {{ display: none; }} }}
                        </style>
                        </head><body>
                        <button class="btn-print" onclick="window.print()">🖨️ IMPRIMIR HOJA DE RUTA FOR-23 (PDF)</button>

                        <table>
                          <tr>
                            <td style="width:25%; font-weight:bold; font-size:9pt;">MEDIPORT-TDA</td>
                            <td style="width:50%;" class="header-title">PLANIFICACION Y REGISTRO DE HOJA DE RUTA</td>
                            <td style="width:25%; text-align:left; font-size:7pt;">Código: FOR-23<br>Versión/Revisión: 01.2<br>Fecha: 15-12-2025</td>
                          </tr>
                        </table>

                        <table>
                          <tr>
                            <td class="meta-td" style="width:60%;">CONDUCTOR SUPERVISOR: {conductor_nombre}</td>
                            <td class="meta-td" style="width:40%;">PLACA DEL VEHICULO: {placa_activa}</td>
                          </tr>
                          <tr>
                            <td class="meta-td">AUXILIAR DE TRANSPORTE 1: {aux1_val}</td>
                            <td class="meta-td">AUXILIAR DE TRANSPORTE 2: {aux2_val}</td>
                          </tr>
                        </table>

                        <table>
                          <thead>
                            <tr>
                              <th colspan="10">PLANIFICACION DE LA HOJA DE RUTA</th>
                              <th colspan="6">REGISTRO DE LA HOJA DE RUTA</th>
                            </tr>
                            <tr>
                              <th style="width:6%;">FECHA</th>
                              <th style="width:6%;">GR. TDA</th>
                              <th style="width:8%;">PEDIDO</th>
                              <th style="width:7%;">GR. CLIENTE</th>
                              <th style="width:5%;">BULTOS</th>
                              <th style="width:5%;">TIPO PROD.</th>
                              <th style="width:9%;">TEMP. (°C)</th>
                              <th style="width:6%;">EMBALAJE</th>
                              <th style="width:6%;">TIEMPO EMB.</th>
                              <th style="width:8%;">DISTRITO</th>
                              <th style="width:6%;">H. SALIDA</th>
                              <th style="width:6%;">H. LLEGADA</th>
                              <th style="width:5%;">ESPERA</th>
                              <th style="width:6%;">H. PARTIDA</th>
                              <th style="width:11%;">OBSERVACIONES</th>
                              <th style="width:4%;">V°B°</th>
                            </tr>
                          </thead>
                          <tbody>
                            {filas_html}
                          </tbody>
                        </table>

                        <div class="leyenda">
                            LEYENDA: PF:PRODUCTO FARMACEUTICO / DM: DISPOSITIVO MEDICO / PS: PRODUCTO SANITARIO / OTR: OTROS
                        </div>

                        <table style="margin-top:15px;">
                          <tr>
                            <td style="height:35px; vertical-align:bottom;"><b>CONDUCTOR SUPERVISOR</b></td>
                            <td style="height:35px; vertical-align:bottom;"><b>AUXILIAR DE TRANSPORTE 1</b></td>
                            <td style="height:35px; vertical-align:bottom;"><b>AUXILIAR DE TRANSPORTE 2</b></td>
                          </tr>
                        </table>
                        </body></html>
                        """
                        
                        components.html(html_for23, height=650, scrolling=True)
        else:
            st.warning("⚠️ No hay una ruta activa en el sistema. El administrador debe cargar el Excel.")

    # ==========================================
    # 3. DASHBOARD / ESTADO DE LA RUTA
    # ==========================================
    elif menu == "3. Dashboard / Avance de Ruta":
        st.title("📊 Resumen y Porcentaje de Ruta")
        
        df_global = cargar_ruta_disco()
        if df_global is not None and not df_global.empty:
            if es_admin:
                df_permitido = df_global
            else:
                mask_cond = df_global["Conductor"].apply(lambda x: coincide_conductor(x, user_info["nombre"]))
                df_permitido = df_global[mask_cond]
            
            if df_permitido.empty:
                st.warning(f"⚠️ No hay guías asignadas hoy para **{user_info['nombre']}**.")
            else:
                df_unidades = df_permitido[["Placa", "Conductor"]].drop_duplicates()
                opcion_todas = "🌐 TODAS LAS RUTAS (Consolidado General de Flota)"
                
                if es_admin:
                    opciones_unidades = [opcion_todas] + [
                        f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()
                    ]
                    sel_unidad_dash = st.selectbox("Seleccionar Vista o Vehículo a Monitorear:", opciones_unidades)
                else:
                    opciones_unidades = [f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()]
                    if len(opciones_unidades) > 1:
                        sel_unidad_dash = st.selectbox("Seleccionar Vehículo:", opciones_unidades)
                    else:
                        sel_unidad_dash = opciones_unidades[0]
                        st.info(f"🚚 **Monitoreando tu Ruta:** {sel_unidad_dash}")
                
                if sel_unidad_dash == opcion_todas:
                    df_dash = df_permitido.copy()
                    titulo_avance = "Avance Global de Flota"
                else:
                    placa_dash, cond_dash = sel_unidad_dash.split(" - ", 1)
                    df_dash = df_permitido[
                        (df_permitido["Placa"] == placa_dash) & (df_permitido["Conductor"] == cond_dash)
                    ].copy()
                    titulo_avance = f"Avance de Ruta ({placa_dash})"
                
                total_pedidos = len(df_dash)
                cant_en = (df_dash["Estado"] == "EN").sum()
                cant_er = (df_dash["Estado"] == "ER").sum()
                cant_fh = (df_dash["Estado"] == "FH").sum()
                cant_ce = (df_dash["Estado"] == "CE").sum()
                
                cant_gestionados = cant_en + cant_fh + cant_ce
                porcentaje_avance = int((cant_gestionados / total_pedidos) * 100) if total_pedidos > 0 else 0
                
                pct_en = round((cant_en / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_er = round((cant_er / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_fh = round((cant_fh / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_ce = round((cant_ce / total_pedidos) * 100, 1) if total_pedidos > 0 else 0

                st.markdown(f"### {titulo_avance}: **{porcentaje_avance}% Completado** ({cant_gestionados} de {total_pedidos})")
                st.progress(porcentaje_avance / 100)
                
                st.divider()
                
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.markdown(f"""<div class="metric-box"><div style="color:#27ae60;" class="metric-value">{cant_en}</div><div style="font-size:12px;"><b>ENTREGADOS (EN)</b><br>{pct_en}%</div></div>""", unsafe_allow_html=True)
                with m2:
                    st.markdown(f"""<div class="metric-box"><div style="color:#f1c40f;" class="metric-value">{cant_er}</div><div style="font-size:12px;"><b>EN RUTA (ER)</b><br>{pct_er}%</div></div>""", unsafe_allow_html=True)
                with m3:
                    st.markdown(f"""<div class="metric-box"><div style="color:#e74c3c;" class="metric-value">{cant_fh}</div><div style="font-size:12px;"><b>FUERA HORA (FH)</b><br>{pct_fh}%</div></div>""", unsafe_allow_html=True)
                with m4:
                    st.markdown(f"""<div class="metric-box"><div style="color:#7f8c8d;" class="metric-value">{cant_ce}</div><div style="font-size:12px;"><b>CERRADOS (CE)</b><br>{pct_ce}%</div></div>""", unsafe_allow_html=True)

                if sel_unidad_dash == opcion_todas and es_admin:
                    st.divider()
                    st.markdown("### 🚚 Avance por Vehículo / Conductor:")
                    resumen_rutas = []
                    for (placa, conductor), grupo in df_permitido.groupby(["Placa", "Conductor"], sort=False):
                        tot = len(grupo)
                        en = (grupo["Estado"] == "EN").sum()
                        er = (grupo["Estado"] == "ER").sum()
                        fh = (grupo["Estado"] == "FH").sum()
                        ce = (grupo["Estado"] == "CE").sum()
                        gest = en + fh + ce
                        pct = f"{int((gest / tot) * 100)}%" if tot > 0 else "0%"
                        resumen_rutas.append({
                            "Placa": placa,
                            "Conductor": conductor,
                            "Total": tot,
                            "EN": en,
                            "ER": er,
                            "FH": fh,
                            "CE": ce,
                            "% Avance": pct
                        })
                    st.dataframe(pd.DataFrame(resumen_rutas), use_container_width=True, hide_index=True)

                st.divider()
                st.markdown("### 📋 Detalle Consolidado de Pedidos y Guías:")
                
                busqueda = st.text_input("🔍 Buscar pedido (202612...), guía, cliente o distrito:", placeholder="Ej: 2026120451, 50594, Clínica...")
                if busqueda.strip():
                    q = busqueda.strip().lower()
                    mask = (
                        df_dash["Pedido"].str.lower().str.contains(q, na=False) |
                        df_dash["Guia"].str.lower().str.contains(q, na=False) |
                        df_dash["Cliente"].str.lower().str.contains(q, na=False) |
                        df_dash["Distrito"].str.lower().str.contains(q, na=False)
                    )
                    df_mostrar = df_dash[mask]
                else:
                    df_mostrar = df_dash

                columnas_detalle = ["Placa", "Conductor", "Pedido", "Guia", "Cliente", "Distrito", "Estado", "Hora_Llegada", "Hora_Entrega", "Observaciones"]
                if sel_unidad_dash != opcion_todas:
                    columnas_detalle = ["Pedido", "Guia", "Cliente", "Distrito", "Estado", "Hora_Llegada", "Hora_Entrega", "Observaciones"]

                st.dataframe(df_mostrar[columnas_detalle], use_container_width=True, hide_index=True)
            
        else:
            st.warning("⚠️ No hay datos cargados actualmente.")# ==========================================
    # 2. VISTA DE RUTA EN CAMPO (FOR-23 MÓVIL)
    # ==========================================
    elif menu == "2. Mi Ruta en Campo (FOR-23)":
        df_global = cargar_ruta_disco()
        
        if df_global is not None and not df_global.empty:
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")
            
            if es_admin:
                df_permitido = df_global
            else:
                mask_cond = df_global["Conductor"].apply(lambda x: coincide_conductor(x, user_info["nombre"]))
                df_permitido = df_global[mask_cond]
            
            if df_permitido.empty:
                st.warning(f"⚠️ No tienes una ruta asignada hoy para **{user_info['nombre']}**. Consulta con Operaciones.")
            else:
                df_unidades = df_permitido[["Placa", "Conductor"]].drop_duplicates()
                opciones_unidades = [f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()]
                
                if es_admin or len(opciones_unidades) > 1:
                    sel_unidad = st.selectbox("🚚 Vehículo / Ruta Seleccionada:", opciones_unidades)
                else:
                    sel_unidad = opciones_unidades[0]
                    st.info(f"🚚 **Tu Unidad Asignada:** {sel_unidad}")
                
                placa_activa, conductor_sel = sel_unidad.split(" - ", 1)
                indices_ruta = df_global[(df_global["Placa"] == placa_activa) & (df_global["Conductor"] == conductor_sel)].index.tolist()
                
                if indices_ruta:
                    conductor_nombre = df_global.loc[indices_ruta[0], "Conductor"]
                    
                    total_p = len(indices_ruta)
                    atendidos = (df_global.loc[indices_ruta, "Estado"].isin(["EN", "FH", "CE"])).sum()
                    pendientes = total_p - atendidos
                    porcentaje = int((atendidos / total_p) * 100) if total_p > 0 else 0

                    st.markdown(f"""
                    <div class="for23-header">
                        <div style="font-size:11px; color:#83b2b8; font-weight:bold;">FOR-23 · {fecha_hoy} · {placa_activa}</div>
                        <div style="font-size:18px; font-weight:bold; margin:4px 0;">{conductor_nombre}</div>
                        <div style="font-size:13px; font-weight:bold; margin-top:5px;">
                            Avance: {atendidos}/{total_p} ({porcentaje}%) · Pendientes: {pendientes}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(atendidos / total_p if total_p > 0 else 0.0)

                    # 🔄 PANEL DE REORDENAMIENTO RÁPIDO (OPCIÓN 2)
                    with st.expander("🔄 Reordenar Paradas de Ruta", expanded=False):
                        st.markdown("<div class='reorder-title'>Cambiar el orden de paradas del día:</div>", unsafe_allow_html=True)
                        st.caption("Usa ▲ o ▼ para mover la parada a la posición deseada:")
                        
                        for pos, real_idx in enumerate(indices_ruta):
                            row = df_global.loc[real_idx]
                            c_num, c_inf, c_up, c_dn = st.columns([1, 6, 1.5, 1.5])
                            with c_num:
                                st.markdown(f"<div style='font-weight:bold; margin-top:6px;'>#{pos + 1}</div>", unsafe_allow_html=True)
                            with c_inf:
                                st.markdown(f"<div style='font-size:12.5px; line-height:1.2;'><b>{row['Cliente']}</b><br><span style='color:#666;'>{row['Distrito']} · Ped: {row['Pedido']}</span></div>", unsafe_allow_html=True)
                            with c_up:
                                if pos > 0:
                                    if st.button("▲", key=f"re_up_{real_idx}"):
                                        prev_idx = indices_ruta[pos - 1]
                                        df_global.iloc[real_idx], df_global.iloc[prev_idx] = df_global.iloc[prev_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()
                            with c_dn:
                                if pos < len(indices_ruta) - 1:
                                    if st.button("▼", key=f"re_dn_{real_idx}"):
                                        next_idx = indices_ruta[pos + 1]
                                        df_global.iloc[real_idx], df_global.iloc[next_idx] = df_global.iloc[next_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()

                    with st.expander("👥 Auxiliares de Transporte y Filtro Rápido", expanded=False):
                        c_aux1, c_aux2 = st.columns(2)
                        with c_aux1:
                            aux1_val = st.text_input("Auxiliar 1", value="", key=f"aux1_{placa_activa}", placeholder="Nombre Auxiliar 1")
                        with c_aux2:
                            aux2_val = st.text_input("Auxiliar 2", value="", key=f"aux2_{placa_activa}", placeholder="Nombre Auxiliar 2")
                        
                        filtro_vista = st.radio(
                            "Mostrar paradas:",
                            ["Todas", "Solo Pendientes (ER)", "Ya Gestionadas (EN/FH/CE)"],
                            horizontal=True,
                            key=f"filtro_{placa_activa}"
                        )

                    # --- TARJETAS COMPACTAS DESPLEGABLES ---
                    iconos_estado = {
                        "ER": "🟡 ER",
                        "EN": "🟢 EN",
                        "FH": "🔴 FH",
                        "CE": "⚪ CE"
                    }
                    
                    primera_pendiente_abierta = False

                    for pos, real_idx in enumerate(indices_ruta):
                        row = df_global.loc[real_idx]
                        num_item = pos + 1
                        estado_cod = str(row['Estado']).upper()
                        
                        if filtro_vista == "Solo Pendientes (ER)" and estado_cod != "ER":
                            continue
                        if filtro_vista == "Ya Gestionadas (EN/FH/CE)" and estado_cod == "ER":
                            continue

                        cliente = str(row['Cliente'])
                        distrito = str(row['Distrito'])
                        pedido = str(row['Pedido']) if str(row['Pedido']).strip() else "-"
                        guia = str(row['Guia'])
                        bultos = str(row['Bultos'])
                        ubi_url = str(row['Ubicacion'])
                        
                        badge_st = iconos_estado.get(estado_cod, "🟡 ER")
                        hora_resumen = f" · ⏱️ {row['Hora_Entrega']}" if row['Hora_Entrega'] else ""
                        
                        titulo_compacto = f"#{num_item} | {badge_st} | {cliente} ({distrito}) · Ped: {pedido} · Guía: {guia}{hora_resumen}"
                        
                        expandir_tarjeta = False
                        if estado_cod == "ER" and not primera_pendiente_abierta:
                            expandir_tarjeta = True
                            primera_pendiente_abierta = True

                        with st.expander(titulo_compacto, expanded=expandir_tarjeta):
                            card_class = f"card-{estado_cod.lower()}" if estado_cod.lower() in ["er", "en", "fh", "ce"] else "card-er"
                            
                            st.markdown(f"""
                            <div class="card-detalle {card_class}">
                                <div class="card-info"><span class="badge-pedido">📦 PEDIDO: {pedido}</span> &nbsp; 📄 <b>Guía:</b> {guia}</div>
                                <div class="card-info">🏥 <b>Cliente:</b> {cliente}</div>
                                <div class="card-info">📍 <b>Distrito:</b> {distrito} | 🗳️ <b>Bultos:</b> {bultos}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if "http" in ubi_url.lower():
                                st.markdown(f"🗺️ [**Abrir ubicación en GPS / Google Maps**]({ubi_url})")

                            c_h1, c_h2 = st.columns(2)
                            with c_h1:
                                key_hl = f"txt_hl_{real_idx}"
                                hl_val = str(row["Hora_Llegada"])
                                
                                if st.button("⏱️ REGISTRAR HORA DE LLEGADA", key=f"btn_hl_{real_idx}"):
                                    hora_actual = datetime.now().strftime("%H:%M")
                                    df_global.at[real_idx, "Hora_Llegada"] = hora_actual
                                    st.session_state[key_hl] = hora_actual
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                
                                input_hl = st.text_input("Hora de Llegada", value=hl_val, key=key_hl, label_visibility="collapsed", placeholder="Llegada HH:MM")
                                if input_hl != hl_val:
                                    df_global.at[real_idx, "Hora_Llegada"] = input_hl
                                    guardar_ruta_disco(df_global)

                            with c_h2:
                                key_he = f"txt_he_{real_idx}"
                                he_val = str(row["Hora_Entrega"])
                                
                                if st.button("✅ REGISTRAR HORA DE SALIDA", key=f"btn_he_{real_idx}"):
                                    hora_actual = datetime.now().strftime("%H:%M")
                                    df_global.at[real_idx, "Hora_Entrega"] = hora_actual
                                    df_global.at[real_idx, "Hora_Partida"] = hora_actual
                                    df_global.at[real_idx, "Estado"] = "EN"
                                    st.session_state[key_he] = hora_actual
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                    
                                input_he = st.text_input("Hora de Salida", value=he_val, key=key_he, label_visibility="collapsed", placeholder="Salida HH:MM")
                                if input_he != he_val:
                                    df_global.at[real_idx, "Hora_Entrega"] = input_he
                                    df_global.at[real_idx, "Hora_Partida"] = input_he
                                    guardar_ruta_disco(df_global)

                            c_est, c_up, c_dn = st.columns([2, 1, 1])
                            with c_est:
                                opciones = ["ER (En Ruta)", "EN (Entregado)", "FH (Fuera de Hora)", "CE (Cerrado)"]
                                map_idx = {"ER": 0, "EN": 1, "FH": 2, "CE": 3}
                                curr_st_idx = map_idx.get(estado_cod, 0)
                                
                                st_sel = st.selectbox("Estado", opciones, index=curr_st_idx, key=f"st_{real_idx}")
                                cod_st = st_sel.split(" ")[0]
                                if cod_st != estado_cod:
                                    df_global.at[real_idx, "Estado"] = cod_st
                                    guardar_ruta_disco(df_global)
                                    st.rerun()
                                    
                            with c_up:
                                if pos > 0:
                                    if st.button("▲ Subir", key=f"up_{real_idx}"):
                                        prev_idx = indices_ruta[pos - 1]
                                        df_global.iloc[real_idx], df_global.iloc[prev_idx] = df_global.iloc[prev_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()
                            with c_dn:
                                if pos < len(indices_ruta) - 1:
                                    if st.button("▼ Bajar", key=f"dn_{real_idx}"):
                                        next_idx = indices_ruta[pos + 1]
                                        df_global.iloc[real_idx], df_global.iloc[next_idx] = df_global.iloc[next_idx].copy(), df_global.iloc[real_idx].copy()
                                        guardar_ruta_disco(df_global)
                                        st.rerun()

                            obs_val = str(row["Observaciones"]) if pd.notna(row["Observaciones"]) else ""
                            txt_obs = st.text_input("Observación", value=obs_val, key=f"obs_{real_idx}", placeholder="Escribir observación (ej. Sello conforme, cerrado, etc.)...")
                            if txt_obs != obs_val:
                                df_global.at[real_idx, "Observaciones"] = txt_obs
                                guardar_ruta_disco(df_global)

                            hora_lleg_wsp = row['Hora_Llegada'] if row['Hora_Llegada'] else "-"
                            hora_sal_wsp = row['Hora_Entrega'] if row['Hora_Entrega'] else datetime.now().strftime("%H:%M")
                            mensaje_texto = (
                                f"🚚 *EVIDENCIA DE REPARTO - MEDIPORT*\n\n"
                                f"🔢 *Pedido:* {pedido}\n"
                                f"📄 *Guía:* {guia}\n"
                                f"📌 *Cliente:* {cliente}\n"
                                f"📍 *Distrito:* {distrito}\n"
                                f"📦 *Bultos:* {bultos}\n"
                                f"⏱️ *Hora Llegada:* {hora_lleg_wsp}\n"
                                f"🏁 *Hora Salida:* {hora_sal_wsp}\n"
                                f"✅ *Estado:* {cod_st}"
                            )
                            if txt_obs.strip():
                                mensaje_texto += f"\n📝 *Obs:* {txt_obs.strip()}"

                            mensaje_encoded = urllib.parse.quote(mensaje_texto)
                            url_whatsapp = f"https://api.whatsapp.com/send?text={mensaje_encoded}"
                            
                            st.markdown(
                                f"""
                                <a href="{url_whatsapp}" target="_blank" style="text-decoration: none;">
                                    <div style="
                                        background-color: #25D366;
                                        color: white;
                                        text-align: center;
                                        padding: 10px;
                                        border-radius: 8px;
                                        font-weight: bold;
                                        margin-top: 6px;
                                        font-size: 13.5px;">
                                        📲 Enviar Reporte a WhatsApp
                                    </div>
                                </a>
                                """,
                                unsafe_allow_html=True
                            )

                    # BOTÓN DE FINALIZAR RUTA E IMPRESIÓN OFICIAL FOR-23
                    st.markdown("---")
                    if st.button("🏁 FINALIZAR RUTA Y GENERAR FOR-23 OFICIAL", type="primary", use_container_width=True):
                        st.session_state[f"mostrar_impresion_{placa_activa}"] = True

                    if st.session_state.get(f"mostrar_impresion_{placa_activa}", False):
                        st.success("¡Ruta finalizada! A continuación se presenta la vista de impresión del FOR-23:")
                        
                        filas_html = ""
                        for pos, real_idx in enumerate(indices_ruta):
                            r = df_global.loc[real_idx]
                            obs_txt = str(r['Observaciones']) if r['Observaciones'] else (r['Estado'] if r['Estado'] != "ER" else "")
                            ped_txt = str(r['Pedido']) if str(r['Pedido']).strip() else "-"
                            filas_html += f"""
                            <tr>
                              <td>{fecha_hoy}</td>
                              <td>TDA-08{pos+1:02d}</td>
                              <td>{ped_txt}</td>
                              <td>{r['Guia']}</td>
                              <td>{r['Bultos']}</td>
                              <td>PF</td>
                              <td>15 - 25 °C</td>
                              <td>NO</td>
                              <td>-</td>
                              <td>{r['Distrito']}</td>
                              <td>08:00</td>
                              <td>{r['Hora_Llegada']}</td>
                              <td>10</td>
                              <td>{r['Hora_Entrega']}</td>
                              <td>{obs_txt}</td>
                              <td>V°B°</td>
                            </tr>
                            """
                            
                        html_for23 = f"""
                        <!DOCTYPE html><html><head><meta charset="UTF-8">
                        <style>
                            body {{ font-family: Arial, sans-serif; font-size: 8pt; color: #000; margin: 0; padding: 10px; }}
                            table {{ width: 100%; border-collapse: collapse; margin-bottom: 5px; table-layout: fixed; }}
                            td, th {{ border: 1px solid #000; padding: 3px 2px; text-align: center; font-size: 6.5pt; word-wrap: break-word; }}
                            th {{ background-color: #f2f2f2; font-weight: bold; }}
                            .header-title {{ font-size: 10pt; font-weight: bold; text-align: center; }}
                            .meta-td {{ text-align: left; font-size: 8pt; font-weight: bold; padding: 4px; }}
                            .leyenda {{ border: 1px solid #000; padding: 4px; font-size: 7pt; font-weight: bold; margin: 5px 0; }}
                            .btn-print {{ background-color: #004d5a; color: white; border: none; padding: 10px 18px; font-weight: bold; border-radius: 6px; cursor: pointer; margin-bottom: 10px; width: 100%; font-size: 11pt; }}
                            @media print {{ .btn-print {{ display: none; }} }}
                        </style>
                        </head><body>
                        <button class="btn-print" onclick="window.print()">🖨️ IMPRIMIR HOJA DE RUTA FOR-23 (PDF)</button>

                        <table>
                          <tr>
                            <td style="width:25%; font-weight:bold; font-size:9pt;">MEDIPORT-TDA</td>
                            <td style="width:50%;" class="header-title">PLANIFICACION Y REGISTRO DE HOJA DE RUTA</td>
                            <td style="width:25%; text-align:left; font-size:7pt;">Código: FOR-23<br>Versión/Revisión: 01.2<br>Fecha: 15-12-2025</td>
                          </tr>
                        </table>

                        <table>
                          <tr>
                            <td class="meta-td" style="width:60%;">CONDUCTOR SUPERVISOR: {conductor_nombre}</td>
                            <td class="meta-td" style="width:40%;">PLACA DEL VEHICULO: {placa_activa}</td>
                          </tr>
                          <tr>
                            <td class="meta-td">AUXILIAR DE TRANSPORTE 1: {aux1_val}</td>
                            <td class="meta-td">AUXILIAR DE TRANSPORTE 2: {aux2_val}</td>
                          </tr>
                        </table>

                        <table>
                          <thead>
                            <tr>
                              <th colspan="10">PLANIFICACION DE LA HOJA DE RUTA</th>
                              <th colspan="6">REGISTRO DE LA HOJA DE RUTA</th>
                            </tr>
                            <tr>
                              <th style="width:6%;">FECHA</th>
                              <th style="width:6%;">GR. TDA</th>
                              <th style="width:8%;">PEDIDO</th>
                              <th style="width:7%;">GR. CLIENTE</th>
                              <th style="width:5%;">BULTOS</th>
                              <th style="width:5%;">TIPO PROD.</th>
                              <th style="width:9%;">TEMP. (°C)</th>
                              <th style="width:6%;">EMBALAJE</th>
                              <th style="width:6%;">TIEMPO EMB.</th>
                              <th style="width:8%;">DISTRITO</th>
                              <th style="width:6%;">H. SALIDA</th>
                              <th style="width:6%;">H. LLEGADA</th>
                              <th style="width:5%;">ESPERA</th>
                              <th style="width:6%;">H. PARTIDA</th>
                              <th style="width:11%;">OBSERVACIONES</th>
                              <th style="width:4%;">V°B°</th>
                            </tr>
                          </thead>
                          <tbody>
                            {filas_html}
                          </tbody>
                        </table>

                        <div class="leyenda">
                            LEYENDA: PF:PRODUCTO FARMACEUTICO / DM: DISPOSITIVO MEDICO / PS: PRODUCTO SANITARIO / OTR: OTROS
                        </div>

                        <table style="margin-top:15px;">
                          <tr>
                            <td style="height:35px; vertical-align:bottom;"><b>CONDUCTOR SUPERVISOR</b></td>
                            <td style="height:35px; vertical-align:bottom;"><b>AUXILIAR DE TRANSPORTE 1</b></td>
                            <td style="height:35px; vertical-align:bottom;"><b>AUXILIAR DE TRANSPORTE 2</b></td>
                          </tr>
                        </table>
                        </body></html>
                        """
                        
                        components.html(html_for23, height=650, scrolling=True)
        else:
            st.warning("⚠️ No hay una ruta activa en el sistema. El administrador debe cargar el Excel.")

    # ==========================================
    # 3. DASHBOARD / ESTADO DE LA RUTA
    # ==========================================
    elif menu == "3. Dashboard / Avance de Ruta":
        st.title("📊 Resumen y Porcentaje de Ruta")
        
        df_global = cargar_ruta_disco()
        if df_global is not None and not df_global.empty:
            if es_admin:
                df_permitido = df_global
            else:
                mask_cond = df_global["Conductor"].apply(lambda x: coincide_conductor(x, user_info["nombre"]))
                df_permitido = df_global[mask_cond]
            
            if df_permitido.empty:
                st.warning(f"⚠️ No hay guías asignadas hoy para **{user_info['nombre']}**.")
            else:
                df_unidades = df_permitido[["Placa", "Conductor"]].drop_duplicates()
                opcion_todas = "🌐 TODAS LAS RUTAS (Consolidado General de Flota)"
                
                if es_admin:
                    opciones_unidades = [opcion_todas] + [
                        f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()
                    ]
                    sel_unidad_dash = st.selectbox("Seleccionar Vista o Vehículo a Monitorear:", opciones_unidades)
                else:
                    opciones_unidades = [f"{row['Placa']} - {row['Conductor']}" for _, row in df_unidades.iterrows()]
                    if len(opciones_unidades) > 1:
                        sel_unidad_dash = st.selectbox("Seleccionar Vehículo:", opciones_unidades)
                    else:
                        sel_unidad_dash = opciones_unidades[0]
                        st.info(f"🚚 **Monitoreando tu Ruta:** {sel_unidad_dash}")
                
                if sel_unidad_dash == opcion_todas:
                    df_dash = df_permitido.copy()
                    titulo_avance = "Avance Global de Flota"
                else:
                    placa_dash, cond_dash = sel_unidad_dash.split(" - ", 1)
                    df_dash = df_permitido[
                        (df_permitido["Placa"] == placa_dash) & (df_permitido["Conductor"] == cond_dash)
                    ].copy()
                    titulo_avance = f"Avance de Ruta ({placa_dash})"
                
                total_pedidos = len(df_dash)
                cant_en = (df_dash["Estado"] == "EN").sum()
                cant_er = (df_dash["Estado"] == "ER").sum()
                cant_fh = (df_dash["Estado"] == "FH").sum()
                cant_ce = (df_dash["Estado"] == "CE").sum()
                
                cant_gestionados = cant_en + cant_fh + cant_ce
                porcentaje_avance = int((cant_gestionados / total_pedidos) * 100) if total_pedidos > 0 else 0
                
                pct_en = round((cant_en / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_er = round((cant_er / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_fh = round((cant_fh / total_pedidos) * 100, 1) if total_pedidos > 0 else 0
                pct_ce = round((cant_ce / total_pedidos) * 100, 1) if total_pedidos > 0 else 0

                st.markdown(f"### {titulo_avance}: **{porcentaje_avance}% Completado** ({cant_gestionados} de {total_pedidos})")
                st.progress(porcentaje_avance / 100)
                
                st.divider()
                
                m1, m2, m3, m4 = st.columns(4)
                with m1:
                    st.markdown(f"""<div class="metric-box"><div style="color:#27ae60;" class="metric-value">{cant_en}</div><div style="font-size:12px;"><b>ENTREGADOS (EN)</b><br>{pct_en}%</div></div>""", unsafe_allow_html=True)
                with m2:
                    st.markdown(f"""<div class="metric-box"><div style="color:#f1c40f;" class="metric-value">{cant_er}</div><div style="font-size:12px;"><b>EN RUTA (ER)</b><br>{pct_er}%</div></div>""", unsafe_allow_html=True)
                with m3:
                    st.markdown(f"""<div class="metric-box"><div style="color:#e74c3c;" class="metric-value">{cant_fh}</div><div style="font-size:12px;"><b>FUERA HORA (FH)</b><br>{pct_fh}%</div></div>""", unsafe_allow_html=True)
                with m4:
                    st.markdown(f"""<div class="metric-box"><div style="color:#7f8c8d;" class="metric-value">{cant_ce}</div><div style="font-size:12px;"><b>CERRADOS (CE)</b><br>{pct_ce}%</div></div>""", unsafe_allow_html=True)

                if sel_unidad_dash == opcion_todas and es_admin:
                    st.divider()
                    st.markdown("### 🚚 Avance por Vehículo / Conductor:")
                    resumen_rutas = []
                    for (placa, conductor), grupo in df_permitido.groupby(["Placa", "Conductor"], sort=False):
                        tot = len(grupo)
                        en = (grupo["Estado"] == "EN").sum()
                        er = (grupo["Estado"] == "ER").sum()
                        fh = (grupo["Estado"] == "FH").sum()
                        ce = (grupo["Estado"] == "CE").sum()
                        gest = en + fh + ce
                        pct = f"{int((gest / tot) * 100)}%" if tot > 0 else "0%"
                        resumen_rutas.append({
                            "Placa": placa,
                            "Conductor": conductor,
                            "Total": tot,
                            "EN": en,
                            "ER": er,
                            "FH": fh,
                            "CE": ce,
                            "% Avance": pct
                        })
                    st.dataframe(pd.DataFrame(resumen_rutas), use_container_width=True, hide_index=True)

                st.divider()
                st.markdown("### 📋 Detalle Consolidado de Pedidos y Guías:")
                
                busqueda = st.text_input("🔍 Buscar pedido (202612...), guía, cliente o distrito:", placeholder="Ej: 2026120451, 50594, Clínica...")
                if busqueda.strip():
                    q = busqueda.strip().lower()
                    mask = (
                        df_dash["Pedido"].str.lower().str.contains(q, na=False) |
                        df_dash["Guia"].str.lower().str.contains(q, na=False) |
                        df_dash["Cliente"].str.lower().str.contains(q, na=False) |
                        df_dash["Distrito"].str.lower().str.contains(q, na=False)
                    )
                    df_mostrar = df_dash[mask]
                else:
                    df_mostrar = df_dash

                columnas_detalle = ["Placa", "Conductor", "Pedido", "Guia", "Cliente", "Distrito", "Estado", "Hora_Llegada", "Hora_Entrega", "Observaciones"]
                if sel_unidad_dash != opcion_todas:
                    columnas_detalle = ["Pedido", "Guia", "Cliente", "Distrito", "Estado", "Hora_Llegada", "Hora_Entrega", "Observaciones"]

                st.dataframe(df_mostrar[columnas_detalle], use_container_width=True, hide_index=True)
            
        else:
            st.warning("⚠️ No hay datos cargados actualmente.")
