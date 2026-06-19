import sqlite3

class Database:
    def __init__(self, archivo):
        self.conexion = sqlite3.connect(archivo, check_same_thread=False)
        self.cursor = self.conexion.cursor()

    def crear_tabla(self, contenido, name_tabla):
        self.cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {name_tabla}(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {contenido}
        )
        """)
        self.conexion.commit()

    def agregar_registro(self, contenido: dict, name_tabla: str):
        self.cursor.execute(
            f"INSERT INTO {name_tabla}({', '.join(contenido.keys())}) VALUES ({', '.join('?' * len(contenido))})",
            tuple(contenido.values())
        )
        self.conexion.commit()

    def obtener_registros(self, name_tabla: str):
        self.cursor.execute(f"SELECT * FROM {name_tabla}")
        return self.cursor.fetchall()


    def obtener_registro_por_parametro(self, name_tabla: str, parametro: str, valor):
        self.cursor.execute(f"SELECT * FROM {name_tabla} WHERE {parametro} = ?", (valor,))
        return self.cursor.fetchall()

    def eliminar_registro(self, contenido: dict, name_tabla: str):
        self.cursor.execute(
            f"DELETE FROM {name_tabla} WHERE {', '.join(f'{k} = ?' for k in contenido.keys())}",
            tuple(contenido.values())
        )
        self.conexion.commit()

    def delete_all_registros(self, name_tabla: str):
        self.cursor.execute(f"DELETE FROM {name_tabla}")
        self.conexion.commit()

    def cerrar(self):
        self.conexion.close()
