import numpy as np, car_shape as S
x=np.array([0,20,48.7,81.5,95,101.3,107.8,114.4,121,127.5,133.5,138.5]); E=np.stack([x,S.YE(x),S.ZE(x)],1)
CURVES=[(E,(255,80,60))]
