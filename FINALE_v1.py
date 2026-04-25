import cv2 as cv
import numpy as np
import mss
import pygetwindow as gw
from math import atan2, sin, cos, pi
import serial
import time
from ultralytics import YOLO

# =========================
# CONFIGURAZIONE
# =========================
SERIAL_PORT = 'COM5'
BAUD_RATE = 9600
SCRCPY_WINDOW_TITLE = '23124RA7EO'
YOLO_MODEL_PATH = 'best.pt'
YOLO_CONFIDENCE = 0.5
ARUCO_IDS = [23, 42]
SHOW_DEBUG_FULL = False

# Se vuoi usare il ritaglio dell'area video dentro scrcpy:
USE_CROP = False

# Valori di crop manuale da regolare se necessario
CROP_TOP = 0
CROP_BOTTOM = 720
CROP_LEFT = 0
CROP_RIGHT = 1280

# Se vuoi rimuovere i bordi della finestra di scrcpy
REMOVE_WINDOW_BORDERS = True
BORDER_TOP = 32      # barra titolo Windows circa
BORDER_LEFT = 8
BORDER_RIGHT = 8
BORDER_BOTTOM = 8

# =========================
# CONNESSIONE ARDUINO
# =========================
try:
    arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print("Arduino connesso correttamente.")
except serial.SerialException as e:
    print(f"Errore: impossibile connettersi ad Arduino su {SERIAL_PORT} -> {e}")
    print("Il programma verrà terminato.")
    exit()

# =========================
# CARICAMENTO MODELLO YOLO
# =========================
try:
    model = YOLO(YOLO_MODEL_PATH)
    print(f"Modello YOLO caricato correttamente: {YOLO_MODEL_PATH}")
except Exception as e:
    print(f"Errore nel caricamento del modello YOLO '{YOLO_MODEL_PATH}': {e}")
    print("Il programma verrà terminato.")
    exit()


def get_scrcpy_window():
    windows = [w for w in gw.getAllWindows() if SCRCPY_WINDOW_TITLE.lower() in w.title.lower()]

    if not windows:
        raise Exception(f"Finestra '{SCRCPY_WINDOW_TITLE}' non trovata.")

    win = windows[0]
    print(f"Finestra trovata: {win.title}")

    if win.isMinimized:
        raise Exception("La finestra di scrcpy è minimizzata. Ripristinala prima di continuare.")

    if win.width == 0 or win.height == 0:
        raise Exception("La finestra di scrcpy ha dimensioni nulle.")

    return win


def get_scrcpy_window_region():
    win = get_scrcpy_window()

    left = win.left
    top = win.top
    width = win.width
    height = win.height

    if REMOVE_WINDOW_BORDERS:
        left += BORDER_LEFT
        top += BORDER_TOP
        width -= (BORDER_LEFT + BORDER_RIGHT)
        height -= (BORDER_TOP + BORDER_BOTTOM)

    if width <= 0 or height <= 0:
        raise Exception("Dimensioni finestra scrcpy non valide dopo rimozione bordi.")

    return {
        "top": top,
        "left": left,
        "width": width,
        "height": height
    }


class ArucoTracker:
    def __init__(self, aruco_numbers):
        self.aruco_numbers = aruco_numbers
        self.arucoDict = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_ARUCO_ORIGINAL)
        self.arucoParams = cv.aruco.DetectorParameters()

    def find_markers(self, frame):
        img_w = frame.shape[1]
        img_h = frame.shape[0]

        detector = cv.aruco.ArucoDetector(self.arucoDict, self.arucoParams)
        corners, ids, _ = detector.detectMarkers(frame)

        if ids is not None and len(corners) > 0:
            ids = ids.flatten()

            for markerCorner, markerID in zip(corners, ids):
                if markerID in self.aruco_numbers:
                    pts = markerCorner.reshape((4, 2))
                    topLeft, topRight, bottomRight, bottomLeft = pts

                    topLeft = (int(topLeft[0]), int(topLeft[1]))
                    topRight = (int(topRight[0]), int(topRight[1]))
                    bottomRight = (int(bottomRight[0]), int(bottomRight[1]))
                    bottomLeft = (int(bottomLeft[0]), int(bottomLeft[1]))

                    cv.line(frame, topLeft, topRight, (0, 255, 0), 2)
                    cv.line(frame, topRight, bottomRight, (0, 255, 0), 2)
                    cv.line(frame, bottomRight, bottomLeft, (0, 255, 0), 2)
                    cv.line(frame, bottomLeft, topLeft, (0, 255, 0), 2)

                    cX = int((topLeft[0] + bottomRight[0]) / 2.0)
                    cY = int((topLeft[1] + bottomRight[1]) / 2.0)
                    cXnorm = (cX - img_w / 2) / img_w * 2
                    cYnorm = -(cY - img_h / 2) / img_h * 2

                    cv.circle(frame, (cX, cY), 4, (0, 0, 255), -1)

                    cv.putText(
                        frame,
                        str(markerID),
                        (topLeft[0], topLeft[1] - 15),
                        cv.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 0),
                        2
                    )

                    p_up = [
                        (topLeft[0] + topRight[0]) / 2,
                        (topLeft[1] + topRight[1]) / 2
                    ]
                    p_down = [
                        (bottomLeft[0] + bottomRight[0]) / 2,
                        (bottomLeft[1] + bottomRight[1]) / 2
                    ]

                    angle = -atan2(
                        p_up[1] - p_down[1],
                        p_up[0] - p_down[0]
                    )

                    arrow_length = 0.6 * (
                        (topLeft[0] - topRight[0]) ** 2 +
                        (topLeft[1] - topRight[1]) ** 2
                    ) ** 0.5

                    arrow_end_x = int(cX + arrow_length * cos(angle))
                    arrow_end_y = int(cY - arrow_length * sin(angle))

                    cv.arrowedLine(
                        frame,
                        (cX, cY),
                        (arrow_end_x, arrow_end_y),
                        color=(255, 0, 0),
                        thickness=2,
                        tipLength=0.1
                    )

                    return markerID, (cXnorm, cYnorm), angle, frame

        return None, None, None, frame


def detect_fire_yolo(frame, model, conf_threshold=0.5):
    annotated_frame = frame.copy()
    fire_found = False
    best_box = None
    best_conf = -1.0

    try:
        results = model.predict(source=frame, conf=conf_threshold, verbose=False)

        if results and len(results) > 0:
            result = results[0]

            if result.boxes is not None and len(result.boxes) > 0:
                names = result.names

                for box in result.boxes:
                    cls_id = int(box.cls[0].item())
                    conf = float(box.conf[0].item())
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                    class_name = names.get(cls_id, str(cls_id))

                    cv.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
                    cv.putText(
                        annotated_frame,
                        f"{class_name} {conf:.2f}",
                        (x1, max(y1 - 10, 20)),
                        cv.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 255),
                        2
                    )

                    if conf > best_conf:
                        best_conf = conf
                        best_box = (x1, y1, x2, y2)
                        fire_found = True

        if fire_found and best_box is not None:
            x1, y1, x2, y2 = best_box
            cv.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
            cv.putText(
                annotated_frame,
                "FUOCO",
                (x1, max(y1 - 30, 30)),
                cv.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

    except Exception as e:
        print(f"Errore durante inferenza YOLO: {e}")

    return fire_found, best_box, annotated_frame


# =========================
# INIZIALIZZA TRACKER ARUCO
# =========================
aruco_tracker = ArucoTracker(ARUCO_IDS)

# =========================
# LOOP PRINCIPALE
# =========================
with mss.mss() as sct:
    while True:
        try:
            monitor = get_scrcpy_window_region()
        except Exception as e:
            print(f"Errore finestra scrcpy: {e}")
            break

        screenshot = np.array(sct.grab(monitor))
        frame_full = cv.cvtColor(screenshot, cv.COLOR_BGRA2BGR)

        if SHOW_DEBUG_FULL:
            cv.imshow("DEBUG FULL", frame_full)

        if USE_CROP:
            frame = frame_full[CROP_TOP:CROP_BOTTOM, CROP_LEFT:CROP_RIGHT]
        else:
            frame = frame_full

        # 1) RILEVAMENTO ARUCO
        markerID, errors, angle, frame_aruco = aruco_tracker.find_markers(frame)

        # 2) RILEVAMENTO FUOCO CON YOLO
        fire_found, fire_box, frame_final = detect_fire_yolo(
            frame_aruco,
            model,
            conf_threshold=YOLO_CONFIDENCE
        )

        # 3) INVIO ANGOLO AD ARDUINO
        if markerID is not None and angle is not None:
            angle_deg = int(angle * 180 / pi)
            print(f"Angle: {angle_deg}")

            try:
                arduino.write(f"{angle_deg}\n".encode())
            except Exception as e:
                print(f"Errore invio seriale: {e}")
                print("Arduino disconnesso. Termino il programma.")
                break
        else:
            print("Nessun marker rilevato, nessun comando inviato.")

        # 4) INFO FUOCO
        if fire_found and fire_box is not None:
            x1, y1, x2, y2 = fire_box
            fire_cx = int((x1 + x2) / 2)
            fire_cy = int((y1 + y2) / 2)

            cv.circle(frame_final, (fire_cx, fire_cy), 5, (255, 0, 255), -1)
            print(f"Fuoco rilevato in bbox: ({x1}, {y1}) - ({x2}, {y2})")
        else:
            print("Fuoco non rilevato.")

        # 5) VISUALIZZAZIONE FINALE
        cv.imshow("Video", frame_final)

        # Premi 'd' per uscire
        if cv.waitKey(20) & 0xFF == ord('d'):
            break

# =========================
# CHIUSURA
# =========================
try:
    if arduino.is_open:
        arduino.close()
except Exception:
    pass

cv.destroyAllWindows()