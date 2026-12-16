import sys,json,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks import python as mpp
o=vision.FaceLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path='/tmp/claude-0/s/133810009277/scratchpad/fit/face_landmarker.task'),num_faces=1)
d=vision.FaceLandmarker.create_from_options(o)
def lm(path):
    img=mp.Image.create_from_file(path);r=d.detect(img)
    if not r.face_landmarks:return None
    return np.array([[p.x*img.width,p.y*img.height,p.z*img.width] for p in r.face_landmarks[0]])
if __name__=='__main__':
    for f in sys.argv[1:]:
        L=lm(f);print(f,None if L is None else L.shape)
        if L is not None:np.save(f.replace('.png','_lm.npy'),L)
