import os
import time
import cv2
import threading

from recognition import reconocimiento_facial
from detector import detectar_rostros
from register import add_persona_en_historial, add_unknown_en_historial
from check import check_persona

from check import close_db as close_check_db
from register import close_db as close_register_db

cap = cv2.VideoCapture(0)

nombre_actual = "Desconocido"
procesando = False
hilo_terminado = False  # bandera: se activa solo cuando hay un resultado real de reconocimiento
hilo = None

def reconocer_en_hilo():
    global nombre_actual, procesando, hilo_terminado
    procesando = True

    resultado = reconocimiento_facial()
    if resultado is not None:
        nombre_actual = resultado
        hilo_terminado = True  # solo marcamos "terminado" si hubo un reconocimiento real
        # (si resultado es None, recognition.py sigue en su propio cooldown interno
        #  y no se considera un ciclo de reconocimiento completado)
    
    procesando = False

def actualizar_historial():
    global nombre_actual
    if nombre_actual != "Desconocido":
        resultado_check = check_persona(nombre_actual)
        if resultado_check is not None:
            resultado_add = add_persona_en_historial(nombre_actual)
            print('-'*30)
            for key, value in resultado_add.items():
                print(f"{key}: {value}")
            print('-'*30)
    else:
        resultado_add = add_unknown_en_historial()

        print('-'*30)
        for key, value in resultado_add.items():
            print(f"{key}: {value}")
        print('-'*30)

while True:

    ret, frame = cap.read()

    if not ret:
        break

    faces = detectar_rostros(frame)

    for (x, y, w, h) in faces:

        if not procesando:
            cv2.imwrite("temp.jpg", frame)
            hilo = threading.Thread(target=reconocer_en_hilo, daemon=True)
            hilo.start()

        if hilo_terminado:
            hilo_terminado = False  # se resetea para no repetir actualizar_historial en cada frame
            actualizar_historial()

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)

        cv2.putText(
            frame,
            nombre_actual,
            (x, y-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            2
        )

    cv2.imshow("Reconocimiento Facial", frame)

    if cv2.waitKey(1) == ord("q"):
        break

def close_db():
    close_check_db()
    close_register_db()

close_db()
cap.release()
cv2.destroyAllWindows()