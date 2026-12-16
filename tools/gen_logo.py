#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Writes UMSDroid's own picture: a white phone outline with a green U.

Used for the adaptive launcher icon (foreground + monochrome), the website logo
(assets/umsdroid-logo.svg) and its animated boot emblem (assets/umsdroid-boot.svg).
The shapes and timing match app/src/dev/reverfyx/umsdroid/BootAnimation.java.

usage: python3 tools/gen_logo.py   (from the repository root)
"""
import os

WHITE, GREEN = "#F5F5F7", "#3DDC84"
# Coordinates in BootAnimation's units (origin at the middle of the emblem).
FRAME = (-84, -142, 84, 42, 26)  # left, top, right, bottom, corner radius
U_PATH = "M-34,-96L-34,-48C-34,-10 34,-10 34,-48L34,-96"

# Launcher foreground: the same picture in the 108 x 108 viewport, inside the
# adaptive-icon safe zone (no transform needed; write direct coordinates).
FG_FRAME = (32, 21, 44, 66, 10)  # x, y, width, height, radius
FG_U = "M43,38L43,53C43,65 65,65 65,53L65,38"


def vector(kind):
    if kind == "color":
        frame, u = WHITE, GREEN
    else:
        frame, u = WHITE, WHITE
    x, y, w, h, r = FG_FRAME
    return f'''<?xml version="1.0" encoding="utf-8"?>
<!-- Written by tools/gen_logo.py: the UMSDroid emblem ({kind}). -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#00000000" android:strokeColor="{frame}" android:strokeWidth="3" android:strokeLineCap="round" android:pathData="M{x + r},{y}L{x + w - r},{y}A{r},{r} 0 0 1 {x + w},{y + r}L{x + w},{y + h - r}A{r},{r} 0 0 1 {x + w - r},{y + h}L{x + r},{y + h}A{r},{r} 0 0 1 {x},{y + h - r}L{x},{y + r}A{r},{r} 0 0 1 {x + r},{y}Z" />
    <path android:fillColor="#00000000" android:strokeColor="{u}" android:strokeWidth="4.5" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="{FG_U}" />
</vector>
'''


def logoSvg():
    l, t, r, b, rad = FRAME
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 -200 400 400" width="400" height="400" role="img" aria-label="UMSDroid">
<title>UMSDroid</title>
<desc>UMSDroid's own emblem: a white phone outline with a green U.</desc>
<rect x="-200" y="-200" width="400" height="400" rx="44" fill="#000000"/>
<rect x="{l}" y="{t}" width="{r - l}" height="{b - t}" rx="{rad}" fill="none" stroke="{WHITE}" stroke-width="12"/>
<path d="{U_PATH}" fill="none" stroke="{GREEN}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


def bootSvg():
    l, t, r, b, rad = FRAME
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 -200 400 400" width="400" height="400" role="img" aria-label="UMSDroid">
<title>UMSDroid boot emblem</title>
<desc>UMSDroid's own animated emblem: the white phone outline fades in, then the green U draws itself.</desc>
<rect x="-200" y="-200" width="400" height="400" rx="44" fill="#000000"/>
<rect x="{l}" y="{t}" width="{r - l}" height="{b - t}" rx="{rad}" fill="none" stroke="{WHITE}" stroke-width="12" opacity="0">
  <animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="0s" fill="freeze"/>
</rect>
<path d="{U_PATH}" fill="none" stroke="{GREEN}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">
  <animate attributeName="stroke-dashoffset" from="100" to="0" dur="0.9s" begin="0.35s" fill="freeze"/>
  <animate attributeName="stroke-opacity" values="1;0.55;1" dur="2.8s" begin="1.3s" repeatCount="indefinite"/>
</path>
</svg>
'''


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "app/res/drawable")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "ic_launcher_foreground.xml"), "w") as f:
        f.write(vector("colour"))
    with open(os.path.join(out, "ic_launcher_monochrome.xml"), "w") as f:
        f.write(vector("monochrome"))
    for folder in ("assets", "site"):
        os.makedirs(os.path.join(root, folder), exist_ok=True)
    with open(os.path.join(root, "assets/umsdroid-logo.svg"), "w") as f:
        f.write(logoSvg())
    with open(os.path.join(root, "assets/umsdroid-boot.svg"), "w") as f:
        f.write(bootSvg())
    with open(os.path.join(root, "site/umsdroid-logo.svg"), "w") as f:
        f.write(logoSvg())
    with open(os.path.join(root, "site/umsdroid-boot.svg"), "w") as f:
        f.write(bootSvg())


if __name__ == "__main__":
    main()
