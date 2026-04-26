import cv2 as cv
import numpy as np
import mss
import pygetwindow as gw
from math import atan2, cos, sin, pi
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

# IMPORTANTE:
# Cambia questo se i marker non sono 4x4_50
ARUCO_DICTIONARY = cv.aruco.DICT_4X4_50
# Alternative comuni:
# ARUCO_DICTIONARY = cv.aruco.DICT_5X5_100
# ARUCO_DICTIONARY = cv.aruco.DICT_6X6_250
# ARUCO_DICTIONARY = cv.aruco.DICT_ARUCO_ORIGINAL

USE_ARDUINO = True
USE_YOLO = True
SHOW_DEBUG_FULL = False

USE_CROP = False
CROP_TOP = 0
CROP_BOTTOM = 720
CROP_LEFT = 0
CROP_RIGHT = 1280

REMOVE_WINDOW_BORDERS = True
BORDER_TOP = 32
BORDER_LEFT = 8
BORDER_RIGHT = 8
BORDER_BOTTOM = 8


# =========================
# CONNESSIONE ARDUINO
# =========================
arduino = None

if USE_ARDUINO:
    try:
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("Arduino connesso correttamente.")
    except serial.SerialException as e:
        print(f"Errore Arduino su {SERIAL_PORT}: {e}")
        print("Continuo senza Arduino.")
        arduino = None


# =========================
# CARICAMENTO MODELLO YOLO
# =========================
model = None

if USE_YOLO:
    try:
        model = YOLO(YOLO_MODEL_PATH)
        print(f"Modello YOLO caricato: {YOLO_MODEL_PATH}")
    except Exception as e:
        print(f"Errore caricamento YOLO: {e}")
        print("Continuo senza YOLO.")
        model = None


# =========================
# FINESTRA SCRCPY
# =========================
def get_scrcpy_window():
    windows = [
        w for w in gw.getAllWindows()
        if SCRCPY_WINDOW_TITLE.lower() in w.title.lower()
    ]

    if not windows:
        raise Exception(f"Finestra scrcpy '{SCRCPY_WINDOW_TITLE}' non trovata.")

    win = windows[0]

    if win.isMinimized:
        raise Exception("La finestra scrcpy è minimizzata.")

    if win.width == 0 or win.height == 0:
        raise Exception("Dimensioni finestra scrcpy non valide.")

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
        width -= BORDER_LEFT + BORDER_RIGHT
        height -= BORDER_TOP + BORDER_BOTTOM

    if width <= 0 or height <= 0:
        raise Exception("Dimensioni non valide dopo rimozione bordi.")

    return {
        "top": top,
        "left": left,
        "width": width,
        "height": height
    }


# =========================
# TRACKER ARUCO
# =========================
class ArucoTracker:
    def __init__(self, aruco_ids):
        self.aruco_ids = aruco_ids
        self.aruco_dict = cv.aruco.getPredefinedDictionary(ARUCO_DICTIONARY)

        self.aruco_params = cv.aruco.DetectorParameters()

        # Parametri leggermente più permissivi
        self.aruco_params.adaptiveThreshWinSizeMin = 3
        self.aruco_params.adaptiveThreshWinSizeMax = 23
        self.aruco_params.adaptiveThreshWinSizeStep = 10
        self.aruco_params.minMarkerPerimeterRate = 0.02
        self.aruco_params.maxMarkerPerimeterRate = 4.0
        self.aruco_params.polygonalApproxAccuracyRate = 0.03
        self.aruco_params.minCornerDistanceRate = 0.05
        self.aruco_params.minDistanceToBorder = 3

        self.detector = cv.aruco.ArucoDetector(
            self.aruco_dict,
            self.aruco_params
        )

    def find_markers(self, frame):
        img_h, img_w = frame.shape[:2]

        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

        corners, ids, rejected = self.detector.detectMarkers(gray)

        if ids is None:
            print("Nessun marker ArUco rilevato")
            return None, None, None, frame

        ids = ids.flatten()
        print("IDs ArUco rilevati:", ids)

        cv.aruco.drawDetectedMarkers(frame, corners, ids)

        for marker_corner, marker_id in zip(corners, ids):
            if marker_id not in self.aruco_ids:
                continue

            pts = marker_corner.reshape((4, 2))

            top_left, top_right, bottom_right, bottom_left = pts

            top_left = tuple(map(int, top_left))
            top_right = tuple(map(int, top_right))
            bottom_right = tuple(map(int, bottom_right))
            bottom_left = tuple(map(int, bottom_left))

            cX = int((top_left[0] + bottom_right[0]) / 2)
            cY = int((top_left[1] + bottom_right[1]) / 2)

            cXnorm = (cX - img_w / 2) / img_w * 2
            cYnorm = -(cY - img_h / 2) / img_h * 2

            cv.circle(frame, (cX, cY), 5, (0, 0, 255), -1)

            cv.putText(
                frame,
                f"ID {marker_id}",
                (top_left[0], top_left[1] - 15),
                cv.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            # Calcolo orientamento
            p_up = (
                (top_left[0] + top_right[0]) / 2,
                (top_left[1] + top_right[1]) / 2
            )

            p_down = (
                (bottom_left[0] + bottom_right[0]) / 2,
                (bottom_left[1] + bottom_right[1]) / 2
            )

            angle = -atan2(
                p_up[1] - p_down[1],
                p_up[0] - p_down[0]
            )

            angle_deg = angle * 180 / pi

            arrow_length = 70

            arrow_end_x = int(cX + arrow_length * cos(angle))
            arrow_end_y = int(cY - arrow_length * sin(angle))

            cv.arrowedLine(
                frame,
                (cX, cY),
                (arrow_end_x, arrow_end_y),
                (255, 0, 0),
                3,
                tipLength=0.2
            )

            cv.putText(
                frame,
                f"Angle: {angle_deg:.1f}",
                (cX + 10, cY + 30),
                cv.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2
            )

            return marker_id, (cXnorm, cYnorm), angle, frame

        print(f"Marker trovati, ma non sono tra quelli richiesti: {self.aruco_ids}")
        return None, None, None, frame


# =========================
# YOLO
# =========================
def detect_fire_yolo(frame, model, conf_threshold=0.5):
    annotated_frame = frame.copy()
    fire_found = False
    best_box = None
    best_conf = -1.0

    if model is None:
        return False, None, annotated_frame

    try:
        results = model.predict(
            source=frame,
            conf=conf_threshold,
            verbose=False
        )

        if results and len(results) > 0:
            result = results[0]

            if result.boxes is not None and len(result.boxes) > 0:
                names = result.names

                for box in result.boxes:
                    cls_id = int(box.cls[0].item())
                    conf = float(box.conf[0].item())
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                    class_name = names.get(cls_id, str(cls_id))

                    cv.rectangle(
                        annotated_frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 255),
                        2
                    )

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

            cv.rectangle(
                annotated_frame,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
                3
            )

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
        print(f"Errore YOLO: {e}")

    return fire_found, best_box, annotated_frame


# =========================
# INIZIALIZZAZIONE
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
            frame = frame_full.copy()

        # 1) ARUCO
        marker_id, errors, angle, frame_aruco = aruco_tracker.find_markers(frame)

        if marker_id is not None and angle is not None:
            angle_deg = int(angle * 180 / pi)
            print(f"Marker {marker_id} - Angle: {angle_deg}")

            if arduino is not None and arduino.is_open:
                try:
                    arduino.write(f"{angle_deg}\n".encode())
                except Exception as e:
                    print(f"Errore invio seriale: {e}")
                    arduino = None
        else:
            print("Nessun marker valido, nessun angolo inviato.")

        # 2) YOLO
        if USE_YOLO and model is not None:
            fire_found, fire_box, frame_final = detect_fire_yolo(
                frame_aruco,
                model,
                conf_threshold=YOLO_CONFIDENCE
            )
        else:
            fire_found = False
            fire_box = None
            frame_final = frame_aruco

        # 3) INFO FUOCO
        if fire_found and fire_box is not None:
            x1, y1, x2, y2 = fire_box
            fire_cx = int((x1 + x2) / 2)
            fire_cy = int((y1 + y2) / 2)

            cv.circle(frame_final, (fire_cx, fire_cy), 5, (255, 0, 255), -1)
            print(f"Fuoco rilevato: ({x1}, {y1}) - ({x2}, {y2})")
        else:
            print("Fuoco non rilevato.")

        # 4) VISUALIZZAZIONE
        cv.imshow("Video", frame_final)

        key = cv.waitKey(20) & 0xFF

        if key == ord('d'):
            break

        if key == ord('q'):
            break


# =========================
# CHIUSURA
# =========================
try:
    if arduino is not None and arduino.is_open:
        arduino.close()
except Exception:
    pass

cv.destroyAllWindows()