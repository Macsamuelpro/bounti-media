import cv2, numpy as np, sys, os
G, O = sys.argv[1], sys.argv[2]
def grab(name, inset=0.02, it=6):
    im = cv2.imread(os.path.join(G, name)); h, w = im.shape[:2]
    m = np.zeros((h, w), np.uint8); r = (int(w*inset), int(h*inset), int(w*(1-2*inset)), int(h*(1-2*inset)))
    bg = np.zeros((1, 65), np.float64); fg = np.zeros((1, 65), np.float64)
    cv2.grabCut(im, m, r, bg, fg, it, cv2.GC_INIT_WITH_RECT)
    a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a); k = 1 + int(np.argmax(st[1:, 4])); a = np.where(lab == k, 255, 0).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); a = cv2.GaussianBlur(a, (3, 3), 0)
    ys, xs = np.where(a > 0); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    out = np.dstack([im, a])[y0:y1, x0:x1]; cv2.imwrite(os.path.join(O, "ref_" + name.split("_", 1)[1].rsplit(".", 1)[0] + ".png"), out)
    return out
for n in ["01_palmpay_logo_paper_reference.png", "02_mark_zuckerberg_paper_portrait.png", "03_temu_logo_paper_reference.png", "05_elon_musk_paper_portrait.png", "06_bill_gates_paper_portrait.png"]: grab(n)
grab("04_straw_hat_prop_reference.jpg", 0.03, 8)
# doodles: ink components
im = cv2.imread(os.path.join(G, "09_pirate_doodle_sheet_reference.png")); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
bgv = cv2.medianBlur(g, 61).astype(np.float32); ink = np.clip((bgv - g.astype(np.float32) - 12)/90, 0, 1)
blob = cv2.dilate((ink > 0.25).astype(np.uint8), np.ones((41, 41), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(blob)
k = 0
for i in range(1, n):
    x, y, w, h, area = st[i]
    if w*h < 9000: continue
    a = (ink[y:y+h, x:x+w]*(lab[y:y+h, x:x+w] == i)*255).astype(np.uint8); rgb = np.zeros((h, w, 3), np.uint8) + 30
    cv2.imwrite(os.path.join(O, f"doodle_{k}.png"), np.dstack([rgb, a])); print("doodle", k, x, y, w, h); k += 1
