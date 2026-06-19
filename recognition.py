import os
import time
from deepface import DeepFace

time_init = time.time()
time_limt = 4
take_photo = True

def reconocimiento_facial():
    global time_init, time_limt, take_photo

    if time.time() - time_init > time_limt:
        take_photo = True

    if take_photo:
        try:
            resultado = DeepFace.find(
                img_path="temp.jpg",
                db_path="database",
                model_name="Facenet",
                detector_backend="opencv",
                enforce_detection=False,
                silent=True
            )
            if len(resultado) > 0 and len(resultado[0]) > 0:
                distancia = resultado[0].iloc[0]['distance']
                umbral = 0.4

                if distancia < umbral:
                    nombre = os.path.basename(os.path.dirname(resultado[0].iloc[0]['identity']))
                    print(f"Rostro reconocido: {nombre} (distancia: {distancia})")
                else:
                    nombre = "Desconocido"
            else:
                nombre = "Desconocido"
            
        except Exception as e:
            print(f"Error en reconocimiento: {e}")
            nombre = "Desconocido error"

        take_photo = False
        time_init = time.time()
    else:
        nombre = None

    return nombre