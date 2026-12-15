"""Versões leves (900 px) dos recortes pras cenas com muitos lanches na tela."""
import cv2,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","public","outdoor")
for n in ("capiana","salada","file","passaporte","duplo","batata"):
    im=cv2.imread(os.path.join(P,n+".png"),-1).astype("float32"); a=im[:,:,3:]/255; im[:,:,:3]*=a
    k=min(1,900/im.shape[1]); r=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); r[:,:,:3]/=(r[:,:,3:]/255).clip(1e-3); cv2.imwrite(os.path.join(P,f"m-{n}.png"),r.clip(0,255).astype("uint8")); print(n,r.shape)