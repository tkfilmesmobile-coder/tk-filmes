import cv2, glob, os, sys, numpy as np
d=sys.argv[1]; fs=sorted(glob.glob(os.path.join(d,"*.jpg"))); fs=[f for f in fs if not os.path.basename(f).startswith("_")]; ims=[]
for p in fs:
    im=cv2.resize(cv2.imread(p),(270,480)); cv2.rectangle(im,(0,0),(120,22),(0,0,0),-1); cv2.putText(im,os.path.basename(p)[:-4],(3,16),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,255),1); ims.append(im)
while len(ims)%7: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(os.path.join(d,"_folha.jpg"),np.vstack([np.hstack(ims[i:i+7]) for i in range(0,len(ims),7)]),[cv2.IMWRITE_JPEG_QUALITY,85])
