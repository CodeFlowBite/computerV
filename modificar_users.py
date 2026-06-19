from database import Database

db = Database("usuarios.db")
db.crear_tabla("nombre TEXT, status TEXT", "usuarios")

if __name__ == "__main__":
    """ Este script se utiliza para modificar la base de datos de usuarios. Se pueden agregar nuevos usuarios o eliminar todos los registros existentes. """

    # Agregar nuevos usuarios
    # Advertencia: El nombre debe coincidir exactamente con el nombre de la carpeta donde se encuentran las imágenes del usuario
    # Ejemplo de uso:
    db.agregar_registro({"nombre": "Alan", "status": "autorizado"}, "usuarios")

    # Eliminar usuario existente
    db.eliminar_registro({"nombre": "Alan"}, "usuarios")

    # Eliminar todos los registros de la tabla usuarios
    db.delete_all_registros("usuarios")

    db.cerrar()