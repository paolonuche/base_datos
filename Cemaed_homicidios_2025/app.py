from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
import os
import acceso  # Archivo de manejo de usuarios y permisos
from functools import wraps
from base_datos.base_datos_homicidios import (
    guardar_homicidio,
    crear_homicidios,
    carga_masiva_homicidios,
    conectar,
    actualizar_homicidio,
    mostrar_tabla_homicidios,
    eliminar_homicidio
)
import sqlite3




# Configuración básica
app = Flask(__name__,
            template_folder='estructura',
            static_folder='estaticos')

app.secret_key = 'clave_super_secreta'  # Cambiala por algo seguro en producción


@app.before_first_request
def inicializar_bd():
    crear_homicidios()

# Decorador para validar permisos en rutas
def permiso_requerido(permiso):
    def decorador(f):
        @wraps(f)
        def decorada(*args, **kwargs):
            if 'usuario' not in session:
                return redirect(url_for('login'))
            # Admin tiene acceso a todo
            if 'admin' in session.get('permisos', []):
                return f(*args, **kwargs)
            if permiso not in session.get('permisos', []):
                abort(403)  # Forbidden
            return f(*args, **kwargs)
        return decorada
    return decorador

# Ruta principal
@app.route('/')
def inicio():
    return redirect(url_for('login'))

# Ruta de login
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        contrasena = request.form.get('contrasena')
        
        if acceso.verificar_credenciales(usuario, contrasena):
            permisos = acceso.obtener_permisos_usuario(usuario)
            session['usuario'] = usuario
            session['permisos'] = permisos
            return redirect(url_for('selector'))
        else:
            error = 'Credenciales inválidas. Intentá de nuevo.'

    return render_template('acceso.html', error=error)

# Ruta selector (protegida)
@app.route('/selector')
@permiso_requerido('selector')
def selector():
    return render_template('selector.html')

# Cerrar sesión
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Homicidios
@app.route('/form_homicidio', methods=['GET', 'POST'])
@permiso_requerido('admin')
def form_homicidio():
    if request.method == 'POST':
        data = request.form.to_dict()
        guardar_homicidio(data)
        flash("Registro guardado correctamente.")
        return redirect(url_for('tabla_homicidio'))
    return render_template('homicidios/form_homicidio.html')
#------------------------------------------------------#

# -- Listado de homicidios ------------------------------------------------------- #
@app.route('/tabla_homicidio')
@permiso_requerido('admin')
def tabla_homicidio():
    try:
        registros = mostrar_tabla_homicidios()  # Debe devolver lista de diccionarios
    except Exception as e:
        flash(f"Error al cargar registros: {e}", "danger")
        registros = []
    return render_template('homicidios/tabla_homicidio.html', registros=registros)

# -- Editar homicidios ----------------------------------------------------------- #
@app.route('/edit_homicidio/<int:id>', methods=['GET', 'POST'])
@permiso_requerido('admin')
def edit_homicidio(id):
    # 1. Obtener los datos del registro usando conectar()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM casos WHERE id_homicidio = ?", (id,))
    registro = cursor.fetchone()

    if not registro:
        flash("Registro no encontrado", "danger")
        conn.close()
        return redirect(url_for('tabla_homicidio'))

    # Convertir a diccionario para Jinja2
    columnas = [col[0] for col in cursor.description]
    registro_dict = dict(zip(columnas, registro))
    conn.close()

    # 2. Si se envía POST, actualizar el registro usando tu función
    if request.method == 'POST':
        # Excluir 'id_homicidio' del diccionario para no intentar actualizarlo
        datos = {campo: request.form.get(campo, '') for campo in registro_dict.keys() if campo != 'id_homicidio'}
        try:
            actualizar_homicidio(id, datos)
            flash("Registro actualizado correctamente", "success")
        except Exception as e:
            flash(f"Error al actualizar el registro: {e}", "danger")
        return redirect(url_for('tabla_homicidio'))

    # 3. Renderizar el formulario con los datos actuales
    return render_template('homicidios/form_homicidio.html', registro=registro_dict)


    # 3. Renderizar el formulario con los datos actuales
    return render_template('homicidios/form_homicidio.html', registro=registro_dict)

# -- Eliminar homicidios --------------------------------------------------------- #
@app.route('/eliminar_homicidio/<int:id>')
@permiso_requerido('admin')
def eliminar_homicidio_route(id):
    try:
        eliminar_homicidio(id)  # Tu función interna que hace el DELETE en la base
        flash("Registro eliminado correctamente", "success")
    except Exception as e:
        flash(f"No se pudo eliminar el registro: {e}", "danger")
    return redirect(url_for('tabla_homicidio'))
#--------------------------------------------------------#
#------------filtrar registros---------------------------#
@app.route('/filtrar_homicidios', methods=['POST'])
@permiso_requerido('admin')
def filtrar_homicidios():
    conn = conectar()
    cursor = conn.cursor()

    # Obtener valores de los filtros desde el formulario
    num = request.form.get('buscar_num_homicidio', '').strip()
    mes = request.form.get('buscar_mes_homicidio', '').strip()
    anio = request.form.get('buscar_anio_homicidio', '').strip()
    nombre = request.form.get('buscar_nombre_homicidio', '').strip()
    texto = request.form.get('buscar_texto_herido', '').strip()

    # Construir consulta base
    sql = "SELECT * FROM casos WHERE 1=1"
    params = []

    # Agregar filtros dinámicamente
    if num:
        sql += " AND numero_hecho = ?"
        params.append(num)
    if mes:
        sql += " AND mes = ?"
        params.append(mes)
    if anio:
        sql += " AND anio = ?"
        params.append(anio)
    if nombre:
        sql += " AND nombre_apellido LIKE ? COLLATE NOCASE"
        params.append(f"%{nombre}%")
    if texto:
        sql += (" AND (fuente_policial LIKE ? COLLATE NOCASE "
                "OR f_medio LIKE ? COLLATE NOCASE "
                "OR f_m2 LIKE ? COLLATE NOCASE "
                "OR analisis LIKE ? COLLATE NOCASE "
                "OR pa_averiguar LIKE ? COLLATE NOCASE "
                "OR observaciones LIKE ? COLLATE NOCASE)")
        for _ in range(6):
            params.append(f"%{texto}%")

    # Ejecutar consulta y obtener resultados
    cursor.execute(sql, params)
    resultados = cursor.fetchall()

    # Convertir a diccionarios para Jinja2
    columnas = [col[0] for col in cursor.description]
    registros = [dict(zip(columnas, r)) for r in resultados]
    conn.close()

    # Renderizar la misma tabla con los resultados filtrados
    return render_template('homicidios/tabla_homicidio.html', registros=registros)

#--------------------------------------------------------#
#------------estaduisticas-------------------------------#
@app.route('/estadisticas_homicidio')
@permiso_requerido('estadisticas_homicidio')
def estadisticas_homicidio():
    from datetime import datetime
    import sqlite3

    # Diccionario para nombres de meses en español
    meses_es = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }

    hoy = datetime.today()
    anio_actual = hoy.year
    mes_actual = hoy.month

    conn = sqlite3.connect("homicidios_historicos.db")
    cursor = conn.cursor()
# 🔹 Acumulado año anterior (enero -> mes actual)
    cursor.execute("""
        SELECT COUNT(*)
        FROM casos
        WHERE LOWER(REPLACE(REPLACE(participante, 'í', 'i'), 'Í', 'i')) = 'victima'
        AND CAST(substr(fecha,7,4) AS INTEGER) = ?
        AND CAST(substr(fecha,4,2) AS INTEGER) <= ?
    """, (anio_actual - 1, mes_actual))
    acumulado_anio_anterior = cursor.fetchone()[0]

    # 🔹 Total del año anterior
    cursor.execute("""
        SELECT COUNT(*)
        FROM casos
        WHERE LOWER(REPLACE(REPLACE(participante, 'í', 'i'), 'Í', 'i')) = 'victima'
        AND CAST(substr(fecha,7,4) AS INTEGER) = ?
    """, (anio_actual - 1,))
    total_anio_anterior = cursor.fetchone()[0]

    # 🔹 Total del año actual
    cursor.execute("""
        SELECT COUNT(*)
        FROM casos
        WHERE LOWER(REPLACE(REPLACE(participante, 'í', 'i'), 'Í', 'i')) = 'victima'
        AND CAST(substr(fecha,7,4) AS INTEGER) = ?
    """, (anio_actual,))
    total_anio_actual = cursor.fetchone()[0]

    # 🔹 Mes anterior: mismo mes del año anterior
    anio_mes_anterior = anio_actual - 1
    mes_anterior = mes_actual
    cursor.execute("""
        SELECT COUNT(*)
        FROM casos
        WHERE LOWER(REPLACE(REPLACE(participante, 'í', 'i'), 'Í', 'i')) = 'victima'
        AND CAST(substr(fecha,7,4) AS INTEGER) = ?
        AND CAST(substr(fecha,4,2) AS INTEGER) = ?
    """, (anio_mes_anterior, mes_anterior))
    total_mes_anterior = cursor.fetchone()[0]

    # 🔹 Mes actual
    cursor.execute("""
        SELECT COUNT(*)
        FROM casos
        WHERE LOWER(REPLACE(REPLACE(participante, 'í', 'i'), 'Í', 'i')) = 'victima'
        AND CAST(substr(fecha,7,4) AS INTEGER) = ?
        AND CAST(substr(fecha,4,2) AS INTEGER) = ?
    """, (anio_actual, mes_actual))
    total_mes_actual = cursor.fetchone()[0]

    conn.close()

    datos = {
        "anio_anterior": anio_actual - 1,
        "acumulado_anio_anterior": acumulado_anio_anterior,
        "total_anio_anterior": total_anio_anterior,

        "anio_actual": anio_actual,
        "total_anio_actual": total_anio_actual,

        "anio_mes_anterior": anio_mes_anterior,
        "nombre_mes_anterior": meses_es[mes_anterior],
        "total_mes_anterior": total_mes_anterior,

        "nombre_mes_actual": meses_es[mes_actual],
        "total_mes_actual": total_mes_actual,
    }

    return render_template('homicidios/estadisticas_homicidio.html', **datos)
#------------------------------------------------------#


#-------------------------------------------------------#


@app.route('/graficos_homicidio')
@permiso_requerido('graficos_homicidio')
def graficos_homicidio():
    return render_template('homicidios/graficos_homicidio.html')
#----------------------------------------------------------------#
# Consultas SQL
# Consultas SQL
@app.route('/consultas', methods=['GET', 'POST'])
@permiso_requerido('admin')  # Solo admin puede consultar (ejemplo)
def consultas():
    resultados = None
    columnas = None
    mensaje = None
    consulta_sql = ""
    base_datos = "homicidios_historicos.db"  # por ahora solo esta

    if request.method == 'POST':
        consulta_sql = request.form.get("consulta_sql", "")
        base_datos = request.form.get("base_datos", "homicidios_historicos.db")

        if consulta_sql.strip() == "":
            mensaje = "Por favor, ingrese una consulta SQL."
        else:
            try:
                conn = sqlite3.connect(base_datos)
                cursor = conn.cursor()
                cursor.execute(consulta_sql)

                # Si es SELECT mostramos resultados
                if consulta_sql.strip().lower().startswith("select"):
                    resultados = cursor.fetchall()
                    columnas = [desc[0] for desc in cursor.description]
                    if not resultados:
                        mensaje = "La consulta no devolvió resultados."
                else:
                    conn.commit()
                    mensaje = "Consulta ejecutada correctamente."
            except sqlite3.Error as e:
                mensaje = f"Error en la consulta: {e}"
            finally:
                conn.close()

    return render_template(
        "consultas.html",
        resultados=resultados,
        columnas=columnas,
        mensaje=mensaje,
        consulta_sql=consulta_sql,
        base_datos=base_datos
    )


# Ruta para exportar a CSV
@app.route('/exportar_csv', methods=['POST'])
@permiso_requerido('admin')
def exportar_csv():
    base_datos = request.form.get("base_datos", "homicidios_historicos.db")
    consulta_sql = request.form.get("consulta_sql", "")

    if not consulta_sql.strip().lower().startswith("select"):
        flash("Solo se pueden exportar resultados de consultas SELECT.")
        return redirect(url_for('consultas'))

    try:
        conn = sqlite3.connect(base_datos)
        cursor = conn.cursor()
        cursor.execute(consulta_sql)
        resultados = cursor.fetchall()
        columnas = [desc[0] for desc in cursor.description]
    except sqlite3.Error as e:
        flash(f"Error al exportar: {e}")
        return redirect(url_for('consultas'))
    finally:
        conn.close()

    import io, csv
    from flask import Response

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(columnas)
    writer.writerows(resultados)
    output.seek(0)

    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=resultados.csv"}
    )

# ------------------------------Carga masiva--------#
@app.route('/importar', methods=['GET', 'POST'])
@permiso_requerido('admin')
def importar():
    if request.method == 'POST':
        archivo = request.files.get('archivo')
        if archivo:
            carpeta = 'archivos_subidos'
            os.makedirs(carpeta, exist_ok=True)  # ✅ Crea la carpeta si no existe

            ruta = os.path.join(carpeta, archivo.filename)
            archivo.save(ruta)

            # Procesa el CSV
            carga_masiva_homicidios(ruta)

            flash('Archivo cargado y procesado correctamente.')
        else:
            flash('No se seleccionó ningún archivo.')
    return render_template('importar.html')
#-----------------------------------------------------#

# Manejo error 403 (acceso denegado)
@app.errorhandler(403)
def acceso_denegado(e):
    return render_template('403.html'), 403

# Ejecutar app
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
