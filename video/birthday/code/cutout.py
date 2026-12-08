import sys, cv2, numpy as np
sys.path.insert(0, "/tmp/claude-0/s/749624265718/scratchpad/S/v3"); from segmask import person_mask
src, out, pick = sys.argv[1], sys.argv[2], sys.argv[3]   # pick: right|left|all
im = cv2.imread(src); m = person_mask(im)
n, lab, st, cen = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8))
if pick != "all" and n > 2:
    idx = [i for i in range(1, n) if st[i, 4] > 0.02*m.size]
    k = max(idx, key=lambda i: cen[i][0] if pick == "right" else -cen[i][0])
    keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((25, 25), np.uint8)); m = m*keep
rgba = np.dstack([im, (m*255).astype(np.uint8)]); cv2.imwrite(out, rgba)
prev = im.astype(np.float32)*m[..., None] + np.array([230, 240, 245], np.float32)*(1 - m[..., None]); cv2.imwrite(out.replace(".png", "_prev.jpg"), cv2.resize(prev, None, fx=0.4, fy=0.4))
print(out, n - 1, "components")
