from database import Database

db = Database("usuarios.db")
db.crear_tabla("nombre TEXT, status TEXT", "usuarios")

def check_persona(nombre):
    result = db.obtener_registro_por_parametro("usuarios", "nombre", nombre)
    if not result:
        return None
    return result

def close_db():
    db.cerrar()