import cv2
import numpy as np
from PIL import Image

def deskew_image(image):
    """
    Detect and correct skew/rotation in image.
    """
    gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 100, minLineLength=100, maxLineGap=10)
    if lines is not None:
        angles = []
        for [[x1, y1, x2, y2]] in lines:
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            angles.append(angle)
        if angles:
            median_angle = np.median(angles)
            if abs(median_angle) > 0.5:  # threshold for correction
                h, w = np.array(image).shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                rotated = cv2.warpAffine(np.array(image), M, (w, h), flags=cv2.INTER_CUBIC,
                                         borderMode=cv2.BORDER_REPLICATE)
                return Image.fromarray(rotated)
    return image


def crop_region(image: Image.Image, bbox: tuple):
    """
    Crop image to bbox (x0, y0, x1, y1).
    """
    x0, y0, x1, y1 = map(int, bbox)
    return image.crop((x0, y0, x1, y1))


def preprocess_image(image):
    """
    Enhanced preprocess: deskew + adaptive threshold.
    """
    image = deskew_image(image)
    gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
    # OTSU adaptive threshold better for varying lighting
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    denoised = cv2.medianBlur(thresh, 3)
    return Image.fromarray(denoised)

