from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    target = ROOT / "data" / "samples"
    target.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (900, 600), "#e8eef2")
    draw = ImageDraw.Draw(image)
    draw.rectangle((45, 45, 855, 555), outline="#1f4e5f", width=5)
    draw.text((80, 80), "SYNTHETIC TEST DOCUMENT - NOT AN ID", fill="#1f4e5f", font=ImageFont.load_default())
    draw.text((80, 140), "Name: SAMPLE PERSON", fill="#243b53", font=ImageFont.load_default())
    draw.text((80, 180), "Reference: TEST ONLY 0000", fill="#243b53", font=ImageFont.load_default())
    draw.text((80, 220), "This document contains no real identity data.", fill="#243b53", font=ImageFont.load_default())
    image.save(target / "synthetic_document.png")
    Image.new("RGB", (640, 480), "#b7c9d3").save(target / "normal_image.png")
    writer = cv2.VideoWriter(str(target / "synthetic_video.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 8.0, (320, 240))
    for index in range(16):
        frame = np.full((240, 320, 3), (185 + index, 200, 210), dtype=np.uint8)
        cv2.putText(frame, f"SYNTHETIC FRAME {index + 1}", (28, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (30, 60, 90), 1, cv2.LINE_AA)
        writer.write(frame)
    writer.release()
    print(f"Created safe synthetic samples in {target}")


if __name__ == "__main__":
    main()