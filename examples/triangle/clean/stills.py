# full-size looks, eight to a sheet, for crowding, edges and spelling.  stills.py OUT T T T ...
import sys, os
sys.path.insert(0, os.path.expanduser('~/.claude/skills/reel/motion')); import run
F = os.path.abspath('.'); m = run.scenes(F); from fx import Stage; import cv2, numpy as np
S = Stage(1.0, m.finish); T = []
for q in sys.argv[2:]:
    S.still(m.reel, float(q), f'work/_{sys.argv[1]}.jpg', n=5); i = cv2.resize(cv2.imread(f'work/_{sys.argv[1]}.jpg'), (486, 864), interpolation=cv2.INTER_AREA); cv2.putText(i, q, (8, 26), 0, .8, (0, 0, 0), 5); cv2.putText(i, q, (8, 26), 0, .8, (0, 255, 255), 2); T.append(i)
while len(T) % 4: T.append(np.zeros_like(T[0]))
cv2.imwrite(f'work/{sys.argv[1]}.jpg', np.vstack([np.hstack(T[k:k + 4]) for k in range(0, len(T), 4)]), [1, 90])
