import numpy as np
from engine import Net
E=[("S","R1",30,4,1),("R1","R2",30,5,1),("R2","D",30,4,1),("S","R3",25,6,1.3),("R3","R4",25,6,1.3),("R4","D",25,6,1.3),
   ("R1","R3",20,4,1.6),("R2","R4",20,4,1.6),("A1","R1",50,2,1),("A2","R1",50,2,1),("A3","R2",50,2,1),("A4","R2",50,2,1)]
NET=Net(E); FLOWS=[("S","D",18.0)]
def attack(total,backup=0.0):
    a=np.zeros(NET.m); q=total/4
    for p in (["A1","R1","R2","D"],["A2","R1","R2","D"],["A3","R2","D"],["A4","R2","D"]): a+=q*NET.vec(p)
    a+=backup*NET.vec(["R3","R4","D"]); return a
