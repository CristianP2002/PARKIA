import re
import urllib.request
import numpy as np
import cv2
import easyocr

class CamaraController:
    def __init__(self):
        self.reader = easyocr.Reader(['en'], gpu=False)

    def leer_placa_desde_celular(self, url_camara: str = "http://192.168.140.20:8080/shot.jpg") -> tuple[bool, str]:
        try:
            url = url_camara.strip().replace("https://", "http://")
            if url.endswith("/video"):
                url = url.replace("/video", "/shot.jpg")
            elif not url.endswith("/shot.jpg"):
                url = url.rstrip("/") + "/shot.jpg"

            respuesta = urllib.request.urlopen(url, timeout=5)
            imagen_bytes = np.asarray(bytearray(respuesta.read()), dtype=np.uint8)
            frame = cv2.imdecode(imagen_bytes, cv2.IMREAD_COLOR)

            if frame is None:
                return False, "No se pudo decodificar la imagen de la cámara."

            resultados = self.reader.readtext(frame, detail=0)
            for texto in resultados:
                limpio = re.sub(r'[^A-Z0-9]', '', texto.upper())
                if re.match(r'^[A-Z]{3}[0-9]{2,3}[A-Z0-9]?$', limpio):
                    return True, limpio

            return False, "No se detectó una placa válida. Acerca más la cámara."
        except Exception as e:
            return False, f"Error de conexión con {url_camara}: {e}"