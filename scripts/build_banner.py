#!/usr/bin/env python3
"""Generate assets/banner.png for the CreditRisk-LoanDefault-PredictionEngine README."""

import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "assets", "banner.png")

ORBITRON = "/usr/share/fonts/sddm-astronaut-theme/Orbitron Black.ttf"
MONO_BOLD = "/usr/share/fonts/TTF/JetBrainsMonoNLNerdFont-Bold.ttf"
MONO_REG = "/usr/share/fonts/TTF/JetBrainsMonoNLNerdFont-Regular.ttf"


def draw_dashed_line(draw, p0, p1, fill, width=1, dash=6, gap=5):
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist == 0:
        return
    dx, dy = (x1 - x0) / dist, (y1 - y0) / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            [(x0 + dx * pos, y0 + dy * pos), (x0 + dx * end, y0 + dy * end)],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    W, H = 1200, 340
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Deep institutional navy gradient backdrop
    bg = Image.new("RGBA", (W, H), (6, 18, 36, 255))
    bdraw = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / (H - 1)
        r = int(6 + 10 * t)
        g = int(18 + 20 * t)
        b = int(36 + 34 * t)
        bdraw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Subtle institutional coordinate grid (alpha-composited so lines stay delicate)
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grid_draw = ImageDraw.Draw(grid)
    for gx in range(0, W, 36):
        grid_draw.line([(gx, 0), (gx, H)], fill=(56, 118, 186, 26), width=1)
    for gy in range(0, H, 36):
        grid_draw.line([(0, gy), (W, gy)], fill=(56, 118, 186, 26), width=1)
    bg = Image.alpha_composite(bg, grid)

    # Soft multi-ring ambient glows (Electric Blue, Emerald, Subtle Gold)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    for step in range(4):
        pad = step * 30
        a = 12 - step * 2
        gdraw.ellipse((20 - pad, 10 - pad, 520 + pad, 320 + pad), fill=(17, 141, 255, a))
        gdraw.ellipse((680 - pad, 0 - pad, 1180 + pad, 340 + pad), fill=(16, 185, 129, max(a - 2, 2)))
        gdraw.ellipse((860 - pad, 120 - pad, 1200 + pad, 360 + pad), fill=(245, 158, 11, max(a - 4, 2)))
    bg = Image.alpha_composite(bg, glow)

    # Rounded card mask
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((2, 2, W - 3, H - 3), radius=20, fill=255)
    im.paste(bg, (0, 0), mask)
    draw = ImageDraw.Draw(im)

    # Outer border & left institutional accent bar
    draw.rounded_rectangle((2, 2, W - 3, H - 3), radius=20, outline=(46, 98, 156, 220), width=2)
    draw.rectangle((44, 42, 50, 298), fill=(17, 141, 255, 255))
    draw.rectangle((44, 232, 50, 298), fill=(16, 185, 129, 255))

    # Fonts
    f_title = ImageFont.truetype(ORBITRON, 46)
    f_title2 = ImageFont.truetype(ORBITRON, 31)
    f_sub = ImageFont.truetype(MONO_BOLD, 16)
    f_pill = ImageFont.truetype(MONO_BOLD, 13)
    f_small = ImageFont.truetype(MONO_REG, 12)
    f_kpi_val = ImageFont.truetype(ORBITRON, 22)
    f_kpi_lbl = ImageFont.truetype(MONO_REG, 11)

    # Top pill tag (auto-fitted width)
    pill_txt = "CREDIT RISK ENGINE // BASEL · IFRS9"
    pill_w = int(draw.textlength(pill_txt, font=f_pill))
    draw.rounded_rectangle((70, 42, 70 + pill_w + 28, 70), radius=8, fill=(12, 42, 68, 235), outline=(16, 185, 129, 210), width=2)
    draw.text((84, 48), pill_txt, font=f_pill, fill=(52, 211, 153, 255))

    # Hero Title
    draw.text((73, 93), "CREDIT RISK", font=f_title, fill=(17, 141, 255, 140))
    draw.text((70, 90), "CREDIT RISK", font=f_title, fill=(248, 250, 252, 255))
    draw.text((70, 146), "DEFAULT PREDICTION ENGINE", font=f_title2, fill=(56, 189, 248, 255))

    # Subtitle
    draw.text((70, 198), "Medallion Pipeline · XGBoost STP · Macro Stress Testing", font=f_sub, fill=(196, 214, 236, 255))

    # Bottom feature chips
    chips = [
        ("2.78M HMDA Loans", (56, 189, 248, 230)),
        ("Power BI 5-Page Suite", (245, 158, 11, 230)),
        ("ECOA & BPMN 2.0", (52, 211, 153, 230)),
    ]
    cx = 70
    for label, col in chips:
        tw = int(draw.textlength(label, font=f_small))
        draw.rounded_rectangle((cx, 244, cx + tw + 22, 272), radius=6, fill=(14, 32, 58, 235), outline=col, width=1)
        draw.text((cx + 11, 250), label, font=f_small, fill=(232, 240, 250, 255))
        cx += tw + 32

    # Subtle bottom metadata line
    draw.text((70, 286), "Sources: CFPB HMDA  |  Federal Reserve FRED  |  FDIC BankFind", font=f_small, fill=(128, 156, 190, 255))

    # Right-side glass telemetry card
    cx0, cy0, cx1, cy1 = 720, 38, 1154, 302
    draw.rounded_rectangle((cx0 + 5, cy0 + 5, cx1 + 5, cy1 + 5), radius=14, fill=(2, 8, 18, 170))
    draw.rounded_rectangle((cx0, cy0, cx1, cy1), radius=14, fill=(10, 24, 46, 245), outline=(48, 108, 174, 220), width=2)

    # Card header
    draw.line([(cx0 + 2, cy0 + 32), (cx1 - 2, cy0 + 32)], fill=(32, 68, 112, 220), width=1)
    draw.ellipse((cx0 + 16, cy0 + 11, cx0 + 25, cy0 + 20), fill=(16, 185, 129, 255))
    draw.text((cx0 + 34, cy0 + 9), "RISK TELEMETRY", font=f_pill, fill=(226, 238, 252, 255))
    stp_txt = "STP < 1 MIN"
    stp_w = int(draw.textlength(stp_txt, font=f_small))
    draw.text((cx1 - 16 - stp_w, cy0 + 10), stp_txt, font=f_small, fill=(52, 211, 153, 255))

    # 2x2 KPI tiles inside top half of card
    kpis = [
        ("$1.11T", "TOTAL EXPOSURE", (56, 189, 248, 255)),
        ("0.9973", "XGBOOST AUC-ROC", (245, 158, 11, 255)),
        ("$196.7B", "EXPOSURE AT RISK", (248, 113, 113, 255)),
        ("-96%", "UNDERWRITING TAT", (52, 211, 153, 255)),
    ]
    for idx, (val, lbl, col) in enumerate(kpis):
        col_i = idx % 2
        row_i = idx // 2
        tx0 = cx0 + 16 + col_i * 204
        ty0 = cy0 + 44 + row_i * 58
        tx1 = tx0 + 194
        ty1 = ty0 + 50
        draw.rounded_rectangle((tx0, ty0, tx1, ty1), radius=8, fill=(15, 34, 62, 235), outline=(36, 76, 124, 210), width=1)
        draw.text((tx0 + 12, ty0 + 6), val, font=f_kpi_val, fill=col)
        draw.text((tx0 + 12, ty0 + 33), lbl, font=f_kpi_lbl, fill=(156, 182, 214, 255))

    # Mini ROC Curve widget inside bottom of card
    px0, py0, px1, py1 = cx0 + 16, cy0 + 164, cx1 - 16, cy1 - 14
    draw.rounded_rectangle((px0, py0, px1, py1), radius=8, fill=(7, 18, 34, 240), outline=(34, 70, 114, 210), width=1)
    draw.text((px0 + 10, py0 + 6), "ROC BENCHMARK", font=f_kpi_lbl, fill=(176, 200, 228, 255))
    draw.text((px1 - 192, py0 + 6), "XGB 0.997  |  LR 0.755", font=f_kpi_lbl, fill=(245, 158, 11, 255))

    # Plot bounds inside mini chart
    gx0, gy0, gx1, gy1 = px0 + 14, py0 + 24, px1 - 14, py1 - 10
    draw.line([(gx0, gy1), (gx1, gy1)], fill=(54, 92, 138, 200), width=1)
    draw.line([(gx0, gy0), (gx0, gy1)], fill=(54, 92, 138, 200), width=1)
    draw_dashed_line(draw, (gx0, gy1), (gx1, gy0), fill=(96, 124, 160, 160), width=1, dash=5, gap=4)

    # Logistic Regression curve (smooth blue arc)
    lr_pts = []
    for i in range(25):
        t = i / 24
        x = gx0 + t * (gx1 - gx0)
        y = gy1 - (t ** 0.45) * (gy1 - gy0)
        lr_pts.append((x, y))
    draw.line(lr_pts, fill=(56, 189, 248, 220), width=2)

    # XGBoost curve (hugging top-left, crisp gold/orange)
    xgb_pts = [
        (gx0, gy1),
        (gx0 + 3, gy0 + 14),
        (gx0 + 9, gy0 + 4),
        (gx0 + 22, gy0 + 1),
        (gx1, gy0),
    ]
    draw.line(xgb_pts, fill=(245, 158, 11, 255), width=3)

    im.save(OUT_PATH)
    print(f"Saved banner {OUT_PATH} ({W}x{H})")


if __name__ == "__main__":
    main()
