from database import Database

db = Database("historial.db")
db.crear_tabla("nombre TEXT, fecha TEXT, status TEXT", "historial")

def get_historial():
    historial = db.obtener_registros("historial")
    if not historial:
        print("No hay registros en el historial.")
        return

    print("Historial de Reconocimientos:")
    print('-'*50)
    for registro in historial:
        print(f"ID: {registro[0]}, Nombre: {registro[1]}, Fecha: {registro[2]}, Status: {registro[3]}")
    print('-'*50)

if __name__ == "__main__":
    get_historial()
    db.cerrar()