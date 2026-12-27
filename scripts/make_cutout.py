#!/usr/bin/env python3
"""source-photo.jpg (white background) -> source-cutout.webp (transparent), used by the hero banner."""
import os
import cv2
import numpy as np
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
img = np.array(Image.open(os.path.join(R, "source-photo.jpg")).convert("RGB"))
h, w = img.shape[:2]
pad = cv2.copyMakeBorder(img, 1, 0, 1, 1, cv2.BORDER_CONSTANT, value=(255, 255, 255))
mask = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
cv2.floodFill(pad, mask, (0, 0), 0, (14,) * 3, (14,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
fg = 255 - mask[2:-1, 2:-2]
fg = cv2.erode(fg, np.ones((3, 3), np.uint8), iterations=1)
a = cv2.GaussianBlur(fg, (0, 0), 1.1).astype(np.float32) / 255
# un-mix the white backdrop from soft edges so no pale halo shows on dark
soft = np.clip((255 - img.min(axis=2).astype(np.float32)) / 90, 0, 1)
edge = cv2.dilate(255 - fg, np.ones((9, 9), np.uint8)) > 0
a = np.where(edge, a * soft, a)
out = np.dstack([img, (a * 255).astype(np.uint8)])
Image.fromarray(out, "RGBA").save(os.path.join(R, "source-cutout.webp"), quality=88)
