"""Wykrywanie osób na zdjęciu - gotowy detektor HOG z OpenCV.

HOG + SVM (cv2.HOGDescriptor_getDefaultPeopleDetector) jest wbudowany
w OpenCV, więc nie trzeba pobierać żadnego modelu.
"""
import cv2
import httpx
import numpy as np

MAX_WIDTH = 800

_hog = cv2.HOGDescriptor()
_hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())


def download_image(url: str) -> np.ndarray:
    response = httpx.get(url, follow_redirects=True, timeout=30,
                         headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    image = cv2.imdecode(np.frombuffer(response.content, np.uint8),
                         cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Pod podanym adresem nie ma obrazu")
    return image


def count_people(image: np.ndarray) -> int:
    # mniejszy obraz = szybsza detekcja
    height, width = image.shape[:2]
    if width > MAX_WIDTH:
        scale = MAX_WIDTH / width
        image = cv2.resize(image, (MAX_WIDTH, int(height * scale)))

    boxes, weights = _hog.detectMultiScale(
        image, winStride=(8, 8), padding=(8, 8), scale=1.05)
    if len(boxes) == 0:
        return 0

    # łączymy nakładające się ramki tej samej osoby (non-maximum suppression)
    rects = [[int(x), int(y), int(w), int(h)] for x, y, w, h in boxes]
    scores = [float(score) for score in np.ravel(weights)]
    kept = cv2.dnn.NMSBoxes(rects, scores, score_threshold=0.5,
                            nms_threshold=0.4)
    return len(kept)


def analyze_url(url: str) -> int:
    return count_people(download_image(url))
