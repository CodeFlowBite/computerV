import cv2

# Detector de rostros
face_cascade = cv2.CascadeClassifier(
    "modelos/haarcascade_frontalface_default.xml"
)

def detectar_rostros(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100)
    )

    return faces