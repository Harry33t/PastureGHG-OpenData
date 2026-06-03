"""
Capture the actual plotly 3D scenes rotating (true WebGL quality) into an MP4,
by driving headless Chromium and rotating the camera frame-by-frame.
Output: outputs/demo/pastureghg_3d.mp4   (replaces the matplotlib version)
Reproduce: python3 scripts/capture_3d_video.py   (needs playwright + ffmpeg)
"""
import os, math, subprocess, pathlib
from playwright.sync_api import sync_playwright

DEMO = pathlib.Path("outputs/demo").resolve()
FR = DEMO / "vidframes"; FR.mkdir(exist_ok=True)
WIDTH, HEIGHT, FPS = 1600, 900, 25

SCENES = [  # (html, n_frames, az0, az1, elev_deg, radius)
    ("_sat_full.html",     160, -180, 180, 24, 1.85),  # 360 spin of the satellite terrain
    ("_terrain_full.html", 110, -150, 30,  26, 1.9),   # sweep of the risk terrain
    ("_ridge_full.html",   110, -150, 30,  30, 2.0),   # sweep across the flux ridge
]

def eye(az_deg, el_deg, r):
    a, e = math.radians(az_deg), math.radians(el_deg)
    return {"x": r*math.cos(e)*math.cos(a), "y": r*math.cos(e)*math.sin(a), "z": r*math.sin(e)}

REL = """([eye]) => { const gd=document.querySelector('.plotly-graph-div');
         return window.Plotly.relayout(gd, {'scene.camera.eye': eye}); }"""

idx = 0
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=[
        "--use-gl=angle", "--use-angle=swiftshader", "--ignore-gpu-blocklist",
        "--enable-webgl", "--in-process-gpu", "--no-sandbox"])
    page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
    for html, nf, az0, az1, el, r in SCENES:
        page.goto((DEMO / html).as_uri())
        page.wait_for_selector("canvas", timeout=20000)
        page.wait_for_timeout(2500)                       # let WebGL settle
        for k in range(nf):
            az = az0 + (az1 - az0) * k / (nf - 1)
            page.evaluate(REL, [eye(az, el, r)])
            page.wait_for_timeout(45)
            page.screenshot(path=str(FR / f"f{idx:04d}.png"))
            idx += 1
        print(f"  captured {nf} frames from {html}")
    browser.close()

subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-r", str(FPS),
                "-i", str(FR / "f%04d.png"), "-vf", "format=yuv420p", "-c:v", "libx264",
                "-preset", "medium", "-crf", "20", str(DEMO / "pastureghg_3d.mp4")], check=True)
subprocess.run(["rm", "-rf", str(FR)])
print(f"built {DEMO/'pastureghg_3d.mp4'}  ({idx} frames, ~{idx/FPS:.0f}s)")
