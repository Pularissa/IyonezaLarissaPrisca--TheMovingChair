import serial
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

PORT='COM3'
BAUD=115200
WINDOW=200
ser=serial.Serial(PORT,BAUD,timeout=1)

pitch_buf=[]
roll_buf=[]
x_idx=[]

fig = plt.figure(figsize=(10,6))
ax1 = fig.add_subplot(2,1,1)
line_pitch, = ax1.plot([], [], label="Pitch")
line_roll, = ax1.plot([], [], label="Roll")
ax1.set_xlim(0, WINDOW); ax1.set_ylim(-180, 180)
ax1.set_xlabel("Samples"); ax1.set_ylabel("Angle")
ax1.legend()

ax2 = fig.add_subplot(2,1,2, projection='3d')
ax2.set_xlim(-2,2); ax2.set_ylim(-2,2); ax2.set_zlim(-2,2)

vertices = np.array([
    [-0.5,-0.5,0],[0.5,-0.5,0],[0.5,0.5,0],[-0.5,0.5,0],
    [-0.5,-0.5,1],[0.5,-0.5,1],[0.5,0.5,1],[-0.5,0.5,1]
])
faces = [[0,1,2,3],[4,5,6,7],[0,1,5,4],[2,3,7,6],[1,2,6,5],[0,3,7,4]]
chair = Poly3DCollection([vertices[f] for f in faces], facecolors='orange', edgecolors='k', alpha=0.8)
ax2.add_collection3d(chair)

def rotation_matrix(pitch, roll):
    pitch_rad = np.radians(pitch)
    roll_rad = np.radians(roll)
    Rx = np.array([[1,0,0],[0,np.cos(roll_rad),-np.sin(roll_rad)],[0,np.sin(roll_rad),np.cos(roll_rad)]])
    Ry = np.array([[np.cos(pitch_rad),0,np.sin(pitch_rad)],[0,1,0],[-np.sin(pitch_rad),0,np.cos(pitch_rad)]])
    return np.dot(Ry, Rx)

plt.ion()
while True:
    try:
        raw=ser.readline().decode(errors='ignore')
        parts=raw.strip().split(',')
        if len(parts)<2: continue
        pitch, roll = map(float, parts[:2])
        pitch_buf.append(pitch); roll_buf.append(roll)
        x_idx.append(len(x_idx)+1 if x_idx else 1)

        line_pitch.set_data(range(len(x_idx)), pitch_buf)
        line_roll.set_data(range(len(x_idx)), roll_buf)
        ax1.set_xlim(max(0,len(x_idx)-WINDOW), max(WINDOW,len(x_idx)))

        R = rotation_matrix(pitch, roll)
        rotated = np.dot(vertices, R.T)
        chair.set_verts([rotated[f] for f in faces])

        plt.pause(0.01)
    except KeyboardInterrupt:
        break
