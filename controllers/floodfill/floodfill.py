from controller import Supervisor
import math
import time
FREE, WALL, FINISH, START = 0, 1, 2, 3

def Create_map():
    # This is manually created map of weboots enviroment 
    # 0 - free space
    # 1 - obstacle
    # 2 - finnish
    # 3 - start

    map_z0 = [[1]*12 for _ in range(12)] #bottom - floor
    map_z1 = [ # z = 1
    [1,1,1,1,1,1,1,1,1,1,1,1],   # <= finnish here
    [1,2,0,1,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,1,0,0,1],
    [1,0,0,1,0,0,1,1,0,0,0,1],
    [1,0,1,1,1,1,1,0,0,0,0,1],
    [1,0,0,1,0,0,1,0,0,0,0,1],
    [1,0,0,1,1,0,1,0,1,1,1,1],
    [1,0,0,0,0,0,1,0,1,0,0,1],
    [1,0,1,1,1,0,1,0,0,0,0,1],
    [1,0,0,1,0,0,1,0,1,0,0,1],
    [1,0,0,1,0,0,1,0,0,0,3,1],    # <= start here 
    [1,1,1,1,1,1,1,1,1,1,1,1],
    ]
    map_z2 = [  # z = 2
    [1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,1,0,0,0,0,1],
    [1,0,1,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,1,1,0,0,0,0,0,0,1],
    [1,0,0,1,0,0,0,0,1,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1],
    ]  
    map_z3 = [  # z = 3
    [1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1],
    ]
    map_z4 = [[1]*12 for _ in range(12)] #top - celling

    grid_3d = [ #value = grid_3d[z][y][x]
    map_z0,
    map_z1,
    map_z2,
    map_z3,
    map_z4
    ]
    return grid_3d


def floodfill():
    # WHAT IT DOES
    # solves 3D matrix with floodfill if possible
    # INPUT: none
    # OUTPUT: 3D matrix filled with numerical values of path and cordinates of finnish in tuple

    grid = Create_map()  #get map
    position = START        # for floodfill wil be incremented until finish found
    found = False          # switches to True if finnish found else False.... stops cycle
    #cycle for finding path
    xf = yf = zf = None

    while not found:
        expanded_any = False

        for z in range(1, 4):
            for y in range(1, 11):
                for x in range(1, 11):
                    if grid[z][y][x] == position:

                        # Check FINISH first (6-neighbors)
                        if grid[z+1][y][x] == FINISH: xf, yf, zf = x,   y,   z+1; grid[z+1][y][x] = position + 1; found = True; break #UP
                        if grid[z-1][y][x] == FINISH: xf, yf, zf = x,   y,   z-1; grid[z-1][y][x] = position + 1; found = True; break #DOWN
                        if grid[z][y-1][x] == FINISH: xf, yf, zf = x,   y-1, z;   grid[z][y-1][x] = position + 1; found = True; break #FRONT
                        if grid[z][y+1][x] == FINISH: xf, yf, zf = x,   y+1, z;   grid[z][y+1][x] = position + 1; found = True; break #BACK
                        if grid[z][y][x-1] == FINISH: xf, yf, zf = x-1, y,   z;   grid[z][y][x-1] = position + 1; found = True; break #LEFT
                        if grid[z][y][x+1] == FINISH: xf, yf, zf = x+1, y,   z;   grid[z][y][x+1] = position + 1; found = True; break #RIGHT

                        # Expand into FREE (write next number)
                        nxt = position + 1
                        if grid[z+1][y][x] == FREE: grid[z+1][y][x] = nxt; expanded_any = True #UP
                        if grid[z-1][y][x] == FREE: grid[z-1][y][x] = nxt; expanded_any = True #DOWN
                        if grid[z][y-1][x] == FREE: grid[z][y-1][x] = nxt; expanded_any = True #FRONT
                        if grid[z][y+1][x] == FREE: grid[z][y+1][x] = nxt; expanded_any = True #BACK
                        if grid[z][y][x-1] == FREE: grid[z][y][x-1] = nxt; expanded_any = True #LEFT
                        if grid[z][y][x+1] == FREE: grid[z][y][x+1] = nxt; expanded_any = True #RIGHT

                if found: break
            if found: break

        if found:
            return grid, (xf, yf, zf)

        if not expanded_any:
            # FINISH unreachable
            return grid, None

        position += 1

def backtrack_to_steps(grid, finish_cell):
    #WHAT ID DOES
    # based on solved grid back tracks from FINNISH to START 
    # create 1D arr path[] filled with instruction of movement
    # in webots each square has 0.25 m so each instruction means move 0.25 m in x+, x-, y+, y-, z+ , z-
    # and outputs 1D instruction list like ['x+','y-','z+',...]

    
    x, y, z = finish_cell
    value = grid[z][y][x]
    found = False
    path = []

    while not found:
        # append instruction to path if reached START retun arr in right order
        #---------------------------------------------------------
        if value == START:
            path.reverse()
            return path
        
        if grid[z][y][x+1] == value - 1: #RIGHT
            path.append('x-')   # reverted becasue we do not start at FINISH but START
            x += 1
            value -= 1
            continue
        if grid[z][y][x-1] == value - 1: #LEFT
            path.append('x+')   # reverted becasue we do not start at FINISH but START
            x -= 1 
            value -= 1
            continue
        if grid[z][y-1][x] == value - 1: #front
            path.append('y-')   
            y -= 1 
            value -= 1
            continue
        if grid[z][y+1][x] == value - 1: #back
            path.append('y+')   
            y += 1 
            value -= 1
            continue
        if grid[z+1][y][x] == value - 1: #up
            path.append('z-')    # reverted becasue we do not start at FINISH but START
            z += 1 
            value -= 1
            continue
        if grid[z-1][y][x] == value - 1: #up
            path.append('z+')   # reverted becasue we do not start at FINISH but START
            z -= 1 
            value -= 1
            continue
       
        # No valid neighbor found -> inconsistent fill or wrong finish_cell
        return None
    
# FOR PRINTING uncomment code below and run code
def print_layer_symbols(grid, z):
    print(f"\nLayer z = {z}")
    for row in grid[z]:
        line = []
        for c in row:
            if c == 1:
                line.append("██")   # wall
            elif c == 0:
                line.append(" .")   # free
            elif c == 2:
                line.append(" F")   # finish
            elif c == 3:
                line.append(" S")   # start
            else:
                line.append(f"{c:2}")  # wavefront number
        print(" ".join(line))
#UNCOMMENT THIS FOR PRINT
#grid, finish_cell = floodfill()
#for z in range(5):
#    print_layer_symbols(grid, z)

#UNCOMMENT THIS FOR INSTRUCTION PRINT
#grid, finish_cell = floodfill()
#instuctions = backtrack_to_steps(grid, finish_cell)
#print(instuctions)

# PRINT
# ['z+', 'y+', 'y+', 'x-', 'x-', 'x-', 'x-', 'x-', 'z-', 'y+', 'x-', 'x-', 'x-', 'y+', 'y+', 'x-', 'y+', 'y+', 'y+', 'y+']
# ==========================================
# 2. WEBOTS CONTROLLER
# ==========================================

from controller import Supervisor
import time
import math

robot = Supervisor()
timestep = int(robot.getBasicTimeStep())

gulicka_node = robot.getFromDef("gulicka2")

if gulicka_node is None:
    print("CHYBA: Nenasiel sa objekt s DEF 'gulica2'!")
    exit()

trans_field = gulicka_node.getField("translation")

START_X = 0
START_Y = 0
START_Z = 0   

SPEED = 5  

print("Hladam cestu...")
grid, finish_cell = floodfill()
if finish_cell:
    instructions = backtrack_to_steps(grid, finish_cell)
    print(f"Cesta najdena! Pocet krokov: {len(instructions)}")
    print(instructions)
else:
    print("Cesta neexistuje!")
    instructions = []

current_pos = [START_X, START_Y, START_Z]


# Znamená to, na koľko "snímkov" (frames) sa rozdelí jeden pohyb o 0.25 metra.
STEPS_PER_MOVE = 20   # Koľko "snímkov" trvá jeden pohyb 
MOVE_DISTANCE = 0.25  # Vzdialenosť 

while instructions:
    # 1. Vyberieme inštrukciu a HNEĎ ju odstránime zo zoznamu
    direction = instructions.pop(0)
    
    # 2. Zistíme cieľovú pozíciu
    target_pos = list(current_pos) 
    
    if direction == 'x+':
        target_pos[0] += MOVE_DISTANCE
    elif direction == 'x-':
        target_pos[0] -= MOVE_DISTANCE
    elif direction == 'y+':
        target_pos[1] += MOVE_DISTANCE
    elif direction == 'y-':
        target_pos[1] -= MOVE_DISTANCE
    elif direction == 'z+':
        target_pos[2] += MOVE_DISTANCE
    elif direction == 'z-':
        target_pos[2] -= MOVE_DISTANCE

    # 3. Vypočítame o koľko sa posunúť v každom kroku simulácie (delta)
    dx = (target_pos[0] - current_pos[0]) / STEPS_PER_MOVE
    dy = (target_pos[1] - current_pos[1]) / STEPS_PER_MOVE
    dz = (target_pos[2] - current_pos[2]) / STEPS_PER_MOVE

    # 4. Samotný plynulý pohyb (loop vnútri loopu)
    for _ in range(STEPS_PER_MOVE):
        current_pos[0] += dx
        current_pos[1] += dy
        current_pos[2] += dz
        
        trans_field.setSFVec3f(current_pos)
        
        # Posunieme simuláciu o jeden "frame"
        robot.step(timestep) 
        
    # Pre istotu zarovnáme na presný cieľ 
    current_pos = target_pos
    trans_field.setSFVec3f(current_pos)
    
    print(f"Vykonal som: {direction}, Ostáva krokov: {len(instructions)}")

print("Hotovo, cieľ dosiahnutý.")