"""The ground: newsprint with the other side of the sheet showing through."""
from press import *
w, h = 1500, 2300; t = PP.stock(w, h, NEWS, 1.1, .55, 31); p = cv2.imread(os.path.join(A, 'page.jpg'), 0)[300:3100, 200:2026]; p = cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
g = np.clip((.62 - cv2.GaussianBlur(p[:, ::-1], (0, 0), 2.6)) / .5, 0, 1)[..., None]
cv2.imencode('.jpg', (np.clip(t * (1 - .085 * g), 0, 1) * 255).astype(np.uint8)[..., ::-1], [1, 94])[1].tofile(os.path.join(A, 'news.jpg'))
