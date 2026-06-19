import os
import time
from database import Database

db_historial = Database("historial.db")
db_historial.crear_tabla("nombre TEXT, fecha TEXT, status TEXT", "historial")

db_usuarios = Database("usuarios.db")
db_usuarios.crear_tabla("nombre TEXT, status TEXT", "usuarios")

def add_persona_en_historial(nombre):
    fecha = time.strftime("%Y-%m-%d %H:%M:%S")
    # verificar si el nombre se encuentra en la base de datos de usuarios
    try:
        result = db_usuarios.obtener_registro_por_parametro("usuarios", "nombre", nombre)
        if not result:
            return {'status': 'error', 'message': f'La persona {nombre} no está registrada en la base de datos de usuarios.'}

        result_historial = db_historial.obtener_registro_por_parametro("historial", "nombre", nombre)
        if len(result_historial) > 0:
            # Verificar si ya se ha agregado un registro para esta persona en el mismo dia
            for registro in result_historial:
                if registro and registro[2].split(" ")[0] == fecha.split(" ")[0]:
                    return {'status': 'error', 'message': f'La persona {nombre} ya ha sido agregada hoy.'}
                
        status_actual = result[0][2]
        db_historial.agregar_registro({"nombre": nombre, "fecha": fecha, "status": status_actual}, "historial")

        return {'status': 'success', 'message': f'Persona {nombre} agregada con éxito.'}
    
    except Exception as e:
        return {'status': 'error', 'message': f'Error al agregar persona {nombre}.', 'error': str(e)}

def add_unknown_en_historial():
    fecha = time.strftime("%Y_%m_%d %H_%M_%S")

    db_historial.agregar_registro({"nombre": "Desconocido", "fecha": fecha, "status": "no autorizado"}, "historial")

    if not os.path.exists("desconocidos"):
        os.makedirs("desconocidos")
    
    os.rename("temp.jpg", f"desconocidos/desconocido_{fecha}.jpg")
    return {'status': 'success', 'message': 'Persona desconocida agregada con exito.'}

def close_db():
    db_usuarios.cerrar()
    db_historial.cerrar()