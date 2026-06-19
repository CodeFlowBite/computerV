from database import Database

db = Database("historial.db")

def clear_historial():
    db.delete_all_registros("historial")
    print("Historial limpiado con éxito.")
    
if __name__ == "__main__":
    clear_historial()
    db.cerrar()