"""size.py : how big Dahoom's car is in the race and where he sits. The same numbers stand in Kart.cs (KartCar of "dahoom")."""
import os
S=float(os.environ.get('S',.57)); K=.0062*S; Q=S/.54              # 1 = the size of the parked car; one unit of the drawings; compared with the first try
BACK=float(os.environ.get('BACK',.10)); UP=float(os.environ.get('UP',.043))   # further back and higher than the others in their cars (metres)
WHEEL=(0,-.145,.650); TILT=20   # his steering wheel before BACK and UP, as in KartHuman of Dahoom (Kart.cs)
