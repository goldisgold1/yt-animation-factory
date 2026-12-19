"""Per-shot camera motion (picture only, MEASURED). Usage: python measure_shot_motion.py <video> <start_s> <end_s> <out.json>
WARNING (2026-12-19): optical flow counts fast foreground particles (dust streaks) and film grain as camera motion.
Always confirm a "fast" reading with the PDF's 30-frame sheet before writing it into a style sheet.

Per-shot camera motion from a video: shot cuts by histogram jump, then median optical flow per shot,
decomposed into pan (x,y), zoom (push in/out) and roll. MEASURED, picture only."""
import cv2, numpy as np, sys, json
path, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
cap = cv2.VideoCapture(path); fps = cap.get(5); cap.set(0, t0*1000)
prev=None; ph=None; shots=[]; cur=None; t=t0
while t < t1:
    ok, f = cap.read()
    if not ok: break
    t = cap.get(0)/1000
    g = cv2.cvtColor(cv2.resize(f,(480,270)), cv2.COLOR_BGR2GRAY)
    h = cv2.calcHist([g],[0],None,[32],[0,256]); h/=h.sum()
    if ph is None or np.abs(h-ph).sum() > 0.5:
        if cur: shots.append(cur)
        cur={"start":round(t,2),"dx":[],"dy":[],"zoom":[],"rot":[]}; prev=g; ph=h; continue
    ph=h
    p0 = cv2.goodFeaturesToTrack(prev, 300, 0.01, 8)
    if p0 is not None and len(p0)>12:
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
        a, b = p0[st==1], p1[st==1]
        if len(a)>12:
            M,_ = cv2.estimateAffinePartial2D(a,b)
            if M is not None:
                s = np.hypot(M[0,0],M[1,0]); cur["zoom"].append(s-1); cur["rot"].append(np.degrees(np.arctan2(M[1,0],M[0,0])))
                cur["dx"].append(M[0,2]); cur["dy"].append(M[1,2])
    prev=g
if cur: shots.append(cur)
out=[]
for i,s in enumerate(shots):
    end = shots[i+1]["start"] if i+1<len(shots) else round(t,2); d=end-s["start"]
    if d<0.4 or not s["dx"]: continue
    m=lambda k: float(np.median(s[k]))
    zoom=m("zoom")*fps*100; dx=m("dx")*fps/480*100; dy=m("dy")*fps/270*100; rot=m("rot")*fps
    kind=[]
    if abs(zoom)>0.6: kind.append("push in" if zoom>0 else "pull out")
    if abs(dx)>1.0: kind.append("pan "+("left" if dx>0 else "right"))
    if abs(dy)>1.0: kind.append("tilt "+("up" if dy>0 else "down"))
    if abs(rot)>0.6: kind.append("roll")
    out.append(dict(start=s["start"],dur=round(d,1),zoom_pct_s=round(zoom,2),pan_x_pct_s=round(dx,1),pan_y_pct_s=round(dy,1),roll_deg_s=round(rot,2),move=", ".join(kind) or "locked / very slow"))
for o in out: print(o)
json.dump(out,open(sys.argv[4],"w"),indent=1)
