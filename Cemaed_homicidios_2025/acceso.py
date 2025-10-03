import sqlite3
import hashlib

DB = 'accesos.db'

def conectar():
    return sqlite3.connect(DB)

def crear_tablas():
    conn = conectar()
    cursor = conn.cursor()
    
    # Tabla usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS acceso (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL UNIQUE,
            contrasena TEXT NOT NULL
        )
    ''')

    # Tabla permisos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS permisos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            permiso TEXT NOT NULL UNIQUE
        )
    ''')

    # Tabla relacion usuarios - permisos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuario_permisos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER,
            permiso_id INTEGER,
            FOREIGN KEY (usuario_id) REFERENCES acceso(id),
            FOREIGN KEY (permiso_id) REFERENCES permisos(id),
            UNIQUE(usuario_id, permiso_id)
        )
    ''')

    conn.commit()
    conn.close()

def crear_usuario(usuario, contrasena):
    hash_contrasena = hashlib.sha256(contrasena.strip().encode()).hexdigest()
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO acceso (usuario, contrasena) VALUES (?, ?)", (usuario.strip(), hash_contrasena))
        conn.commit()
        print(f"✅ Usuario '{usuario}' creado correctamente.")
    except sqlite3.IntegrityError:
        print(f"⚠️ El usuario '{usuario}' ya existe.")
    finally:
        conn.close()

def crear_permiso(nombre_permiso):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO permisos (permiso) VALUES (?)", (nombre_permiso,))
        conn.commit()
        print(f"✅ Permiso '{nombre_permiso}' creado correctamente.")
    except sqlite3.IntegrityError:
        print(f"⚠️ El permiso '{nombre_permiso}' ya existe.")
    finally:
        conn.close()

def asignar_permiso(usuario, permiso):
    conn = conectar()
    cursor = conn.cursor()
    # Buscar id usuario
    cursor.execute("SELECT id FROM acceso WHERE usuario = ?", (usuario,))
    usuario_id = cursor.fetchone()
    if not usuario_id:
        print(f"⚠️ Usuario '{usuario}' no encontrado.")
        conn.close()
        return
    usuario_id = usuario_id[0]

    # Buscar id permiso
    cursor.execute("SELECT id FROM permisos WHERE permiso = ?", (permiso,))
    permiso_id = cursor.fetchone()
    if not permiso_id:
        print(f"⚠️ Permiso '{permiso}' no encontrado.")
        conn.close()
        return
    permiso_id = permiso_id[0]

    try:
        cursor.execute("INSERT INTO usuario_permisos (usuario_id, permiso_id) VALUES (?, ?)", (usuario_id, permiso_id))
        conn.commit()
        print(f"✅ Permiso '{permiso}' asignado a usuario '{usuario}'.")
    except sqlite3.IntegrityError:
        print(f"⚠️ Permiso '{permiso}' ya asignado al usuario '{usuario}'.")
    finally:
        conn.close()

def verificar_credenciales(usuario, contrasena):
    hash_contrasena = hashlib.sha256(contrasena.strip().encode()).hexdigest()
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM acceso WHERE usuario = ? AND contrasena = ?", (usuario.strip(), hash_contrasena))
    resultado = cursor.fetchone()
    conn.close()
    return resultado is not None

def obtener_permisos_usuario(usuario):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.permiso FROM permisos p
        JOIN usuario_permisos up ON p.id = up.permiso_id
        JOIN acceso a ON up.usuario_id = a.id
        WHERE a.usuario = ?
    ''', (usuario,))
    permisos = [fila[0] for fila in cursor.fetchall()]
    conn.close()
    return permisos


# Crear tabla, usuarios, permisos y asignaciones al ejecutar
if __name__ == '__main__':
    crear_tablas()

    # Crear usuarios
    crear_usuario("cemaed_admin", "liliana_enchufe@3653")
    crear_usuario("usuario_limited", "otra_contrasena")

    # Crear permisos
    permisos = [
        "selector",
        "estadisticas_homicidio",
        "graficos_homicidio",
        "admin"  # permiso especial para todo
    ]
    for p in permisos:
        crear_permiso(p)

    # Asignar permisos
    # Admin tiene permiso 'admin'
    asignar_permiso("cemaed_admin", "admin")

    # Usuario limitado tiene permisos específicos
    permisos_limitados = [
        "selector",
        "estadisticas_homicidio",
        "graficos_homicidio"
    ]
    for p in permisos_limitados:
        asignar_permiso("usuario_limited", p)
