import sqlite3
import csv

DB_NAME = "homicidios_historicos.db"

def conectar():
    return sqlite3.connect(DB_NAME)

#crear tablas
def crear_homicidios():
    conn = None
    try:
        conn = conectar()
        cursor = conn.cursor()

        # Tabla única de homicidios con todos los campos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS casos (
                id_homicidio INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_hecho TEXT,
                fecha DATE,
                anio TEXT,
                mes TEXT,
                hora_exacta TEXT,
                lugar_hecho TEXT,
                movil_nombre TEXT,
                subtipo_movil TEXT,
                callegeo TEXT,
                medio_empleado TEXT,
                nombre TEXT,
                apellido TEXT,
                edad TEXT,
                rango_etareo TEXT,
                sexo TEXT,
                participante TEXT,
                fecha_x_dia TEXT,
                dia_semana TEXT,
                fuente_policial TEXT,
                f_medio TEXT,
                f_judicial TEXT,
                f_m2 TEXT,
                cate_911 TEXT,
                analisis TEXT,
                pa_averiguar TEXT,
                estacion TEXT,
                nombre_apellido TEXT,
                hora_exacta2 TEXT,
                rango_est TEXT,
                diurno_noct TEXT,
                fuente_hora TEXT,
                direccion_victima TEXT,
                direccion_agresor TEXT,
                observaciones TEXT,
                vivienda TEXT,
                fallecido_delincuente TEXT
            )
        """)

        # Índices importantes para búsquedas y estadísticas
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_casos_anio_mes ON casos(anio, mes)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_casos_estacion ON casos(estacion)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_casos_lugar ON casos(lugar_hecho)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_casos_participante ON casos(participante)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_casos_movil ON casos(movil_nombre)")

        conn.commit()
        print("✅ La tabla 'casos' y sus índices fueron creados correctamente.")
    except sqlite3.Error as e:
        print(f"❌ Error creando la tabla o índices: {e}")
    finally:
        if conn:
            conn.close()


# funcion guardar un homicidio

def guardar_homicidio(data):
    conn = None
    try:
        conn = conectar()
        cursor = conn.cursor()

        # Columnas válidas en la tabla
        columnas_validas = [
            "numero_hecho", "fecha", "anio", "mes", "hora_exacta", "lugar_hecho",
            "movil_nombre", "subtipo_movil", "callegeo", "medio_empleado",
            "nombre", "apellido", "edad", "rango_etareo", "sexo", "participante",
            "fecha_x_dia", "dia_semana", "fuente_policial", "f_medio", "f_judicial",
            "f_m2", "cate_911", "analisis", "pa_averiguar", "estacion",
            "nombre_apellido", "hora_exacta2", "rango_est", "diurno_noct",
            "fuente_hora", "direccion_victima", "direccion_agresor",
            "observaciones", "vivienda", "fallecido_delincuente"
        ]

        # Filtrar solo columnas válidas
        data_filtrada = {k: v for k, v in data.items() if k in columnas_validas}

        columnas = ', '.join(data_filtrada.keys())
        placeholders = ', '.join(['?'] * len(data_filtrada))
        valores = list(data_filtrada.values())

        sql = f"INSERT INTO casos ({columnas}) VALUES ({placeholders})"
        cursor.execute(sql, valores)

        conn.commit()
        print("✅ Homicidio guardado correctamente. ID:", cursor.lastrowid)
        return cursor.lastrowid
    except sqlite3.Error as e:
        print(f"❌ Error guardando homicidio: {e}")
        return None
    finally:
        if conn:
            conn.close()



#mostrar datos en tabla
def mostrar_tabla_homicidios(filtro=None):
    """
    Devuelve todos los registros de homicidios como lista de diccionarios.
    Parámetro opcional 'filtro' puede ser un diccionario para filtrar resultados, ej:
    filtro = {"anio": "2025", "mes": "08"}
    """
    conn = None
    try:
        conn = conectar()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        sql = "SELECT * FROM casos"
        valores = []

        if filtro:
            condiciones = []
            for clave, valor in filtro.items():
                condiciones.append(f"{clave} = ?")
                valores.append(valor)
            sql += " WHERE " + " AND ".join(condiciones)

        sql += " ORDER BY id_homicidio DESC"  # Último registro cargado primero
        cursor.execute(sql, valores)

        registros = [dict(row) for row in cursor.fetchall()]
        return registros

    except sqlite3.Error as e:
        print(f"❌ Error mostrando homicidios: {e}")
        return []
    finally:
        if conn:
            conn.close()



#---------modificar registro---------------------------------------#
def actualizar_homicidio(id, data):
    """
    Actualiza un registro en la tabla 'casos' usando un diccionario de datos.
    """
    conn = None
    try:
        conn = conectar()
        cursor = conn.cursor()

        # Crear consulta dinámica para los campos enviados
        campos = ", ".join([f"{k} = ?" for k in data.keys()])
        valores = list(data.values())
        valores.append(id)  # Para el WHERE

        sql = f"UPDATE casos SET {campos} WHERE id_homicidio = ?"
        cursor.execute(sql, valores)
        conn.commit()
    except sqlite3.Error as e:
        raise Exception(f"Error actualizando homicidio: {e}")
    finally:
        if conn:
            conn.close()
#--------------eliminar registro#
def eliminar_homicidio(id):
    """
    Elimina un registro de homicidio de la tabla 'casos' según su id.
    """
    conn = None
    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM casos WHERE id_homicidio = ?", (id,))
        conn.commit()
        if cursor.rowcount == 0:
            print(f"No se encontró el registro con id {id}")
        else:
            print(f"Registro con id {id} eliminado correctamente")
    except sqlite3.Error as e:
        print(f"Error al eliminar el registro: {e}")
    finally:
        if conn:
            conn.close()
#-------------------------------#
#------filtros de la tabla------#
#-------------------------------#
# Carga masiva
def carga_masiva_homicidios(ruta_archivo):
    registros_cargados = 0
    registros_error = 0
    try:
        with open(ruta_archivo, newline='', encoding='utf-8') as csvfile:
            lector = csv.DictReader(csvfile)
            for fila in lector:
                try:
                    guardar_homicidio(fila)  # Tu función para guardar un registro
                    registros_cargados += 1
                except Exception as e:
                    print(f"❌ Error fila {lector.line_num}: {e}")
                    registros_error += 1
        print(f"✅ Registros guardados: {registros_cargados}, errores: {registros_error}")
    except Exception as e:
        print(f"❌ Error leyendo archivo: {e}")
#--------------

if __name__ == "__main__":
    crear_homicidios()
