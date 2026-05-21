import subprocess
import sys

# Automatická kontrola a inštalácia NumPy
try:
    import numpy as np
except ImportError:
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy"])
        import numpy as np
    except Exception as e:
        sys.exit(1)




import numpy as np
import math
from controller import Robot

# ==============================================================
# 1. NASTAVENIE TESTU
# ==============================================================
# REŽIM = 'TEST1'  # Priama kinematika (zadáte uhly)
REŽIM = 'TEST2'    # Inverzná kinematika (zadáte súradnice X, Y, Z)

# --- VSTUPY PRE TEST 1 (Uhly v stupňoch) ---
UHLY_VSTUP = [45, 90, 20] # q1, q2, q3

# --- VSTUPY PRE TEST 2 (Cieľový bod v metroch) ---
BOD_VSTUP = [0.6, 0.8, 1.5] # X, Y, Z

# Rozmery ramena
A, B, C, D = 0.5, 0.5, 1.0, 0.8

# ==============================================================
# 2. VÝPOČTOVÉ FUNKCIE
# ==============================================================

def matica_B(alfa):
    """Tvoja matica pre rotáciu okolo Z"""
    return np.array([
        [np.cos(alfa), -np.sin(alfa), 0, 0],
        [np.sin(alfa),  np.cos(alfa), 0, 0],
        [0,             0,            1, 0],
        [0,             0,            0, 1]
    ])

def matica_F(gama):
    """Tvoja matica pre rotáciu okolo Y"""
    return np.array([
        [ np.cos(gama), 0, np.sin(gama), 0],
        [ 0,            1, 0,            0],
        [-np.sin(gama), 0, np.cos(gama), 0],
        [ 0,            0, 0,            1]
    ])

def trans_z(d):
    return np.array([[1,0,0,0], [0,1,0,0], [0,0,1,d], [0,0,0,1]])

def priama_kinematika(q1, q2, q3):
    """DK pomocou tvojich matíc"""
    T = np.eye(4)
    T = T @ trans_z(A)
    T = T @ matica_B(q1)
    T = T @ trans_z(B)
    T = T @ matica_F(q2)
    T = T @ trans_z(C)
    T = T @ matica_F(q3)
    T = T @ trans_z(D)
    return T[0, 3], T[1, 3], T[2, 3]

def inverzna_kinematika(tx, ty, tz):
    """IK pre systém Z-výška a osi Z, Y, Y"""
    # 1. Otočenie základne (Yaw)
    q1 = math.atan2(ty, tx)
    
    # 2. Geometria v rovine (r = horizontálny dosah, h = vertikálna výška)
    r = math.sqrt(tx**2 + ty**2)
    h = tz - (A + B)
    
    # Vzdialenosť od ramenného kĺbu k cieľu
    dist_sq = r**2 + h**2
    dist = math.sqrt(dist_sq)
    
    # Kontrola dosahu (Kosínusová veta vyžaduje, aby bod nebol príliš ďaleko)
    if dist > (C + D) or dist < abs(C - D):
        print(f"!! CHYBA: Bod {tx, ty, tz} je mimo dosahu !!")
        return 0, 0, 0

    # 3. Kosínusová veta pre q3 (Lakeť)
    # $$cos(q3) = \frac{dist^2 - C^2 - D^2}{2 \cdot C \cdot D}$$
    cos_q3 = (dist_sq - C**2 - D**2) / (2 * C * D)
    q3 = math.acos(np.clip(cos_q3, -1, 1)) 
    
    # 4. Uhol q2 (Rameno)
    # alfa: uhol od vertikály k cieľu, beta: vnútorný uhol trojuholníka
    alfa = math.atan2(r, h)
    cos_beta = (C**2 + dist_sq - D**2) / (2 * C * dist)
    beta = math.acos(np.clip(cos_beta, -1, 1))
    
    # Súčtový uhol pre q2
    q2 = alfa - beta
    
    return q1, q2, q3

# ==============================================================
# 3. WEBOTS INTEGRÁCIA
# ==============================================================
robot = Robot()
timestep = int(robot.getBasicTimeStep())

motors = [robot.getDevice('motor1'), robot.getDevice('motor2'), robot.getDevice('motor3')]
sensors = [robot.getDevice('position1'), robot.getDevice('position2'), robot.getDevice('position3')]
gps = robot.getDevice('gps')

for s in sensors: s.enable(timestep)
gps.enable(timestep)

# VÝPOČET CIEĽA
if REŽIM == 'TEST1':
    q_target = [math.radians(a) for a in UHLY_VSTUP]
    print(f"--- TEST 1 (FK): Uhly {UHLY_VSTUP} ---")
else:
    q_target = inverzna_kinematika(BOD_VSTUP[0], BOD_VSTUP[1], BOD_VSTUP[2])
    print(f"--- TEST 2 (IK): Cieľ {BOD_VSTUP} ---")

# Nastavenie motorov
for i in range(3):
    motors[i].setPosition(q_target[i])

while robot.step(timestep) != -1:
    q_real = [s.getValue() for s in sensors]
    g = gps.getValues()
    dk_x, dk_y, dk_z = priama_kinematika(q_real[0], q_real[1], q_real[2])
    
    if not math.isnan(g[0]):
        print("-" * 40)
        if REŽIM == 'TEST2':
            print(f"ŽIADANÝ BOD: X:{BOD_VSTUP[0]:.3f} Y:{BOD_VSTUP[1]:.3f} Z:{BOD_VSTUP[2]:.3f}")
        print(f"MATICE (DK): X:{dk_x:.4f} Y:{dk_y:.4f} Z:{dk_z:.4f}")
        print(f"GPS (REAL):  X:{g[0]:.4f} Y:{g[1]:.4f} Z:{g[2]:.4f}")
        
        # Výpočet chyby od cieľa v milimetroch (iba pre TEST2)
        if REŽIM == 'TEST2':
            error = math.sqrt((BOD_VSTUP[0]-g[0])**2 + (BOD_VSTUP[1]-g[1])**2 + (BOD_VSTUP[2]-g[2])**2)
            print(f"CHYBA CIEĽA: {error*1000:.2f} mm")