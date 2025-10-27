from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import time, random
from math import sin, cos, radians, sqrt, atan2, pi

camera_position = [0.0, 500.0, 500.0]   
fovY = 120
WINDOW_WIDTH, WINDOW_HEIGHT = 1000, 800
ASPECT = WINDOW_WIDTH/float(WINDOW_HEIGHT)


GRID_LENGTH = 600.0   
CELL = 60.0          
PLAYER_Y = 40.0      
PLAYER_SPEED = 240.0 
TURN_SPEED   = 150.0  
STRAFE_SPEED = 220.0  
BULLET_SPEED = 800.0
BULLET_TTL   = 1.8
FIRE_COOLDOWN = 0.16
CHEAT_SPIN_SPEED = 220.0
ENEMY_COUNT = 5
ENEMY_SPEED = 120.0
ENEMY_PULSE_W = 6.0
PLAYER_HIT_R = 55.0
ENEMY_HIT_R  = 50.0
player_position = [0.0, 0.0, 0.0]

class Player:
    def __init__(self):
        self.x, self.z = 0.0, 0.0
        self.yaw = 0.0  
        self.life = 5
        self.score = 0
        self.missed = 0
        self.dead = False
        self.cooldown = 0.0
       
        self.hW = False
        self.hS = False
        self.hA = False
        self.hD = False 
        self.hX = False                                

class Enemy:
    def __init__(self):
        self.x, self.z = self._spawn()
        self.phase = random.random() * 2.0 * pi  

    @staticmethod
    def _spawn():
        r = GRID_LENGTH*0.7
        a = random.random()*3.0*pi
        return r*cos(a), r*sin(a)

class Bullet:
    def __init__(self, x, y, z, yaw):
        self.x, self.y, self.z = x, y, z
        self.yaw = yaw
        self.ttl = BULLET_TTL

player = Player()
enemies = [Enemy() for _ in range(ENEMY_COUNT)]
bullets = []

cheat_mode = False
first_person = False
cheat_auto_follow = False  

def dir_yaw(yaw):
    a = radians(yaw)
    return sin(a), cos(a) 

def left_yaw(yaw):
    # strafe-left direction (perpendicular to forward)
    a = radians(yaw - 90.0)
    return sin(a), cos(a)

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18): 
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix(); glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix(); glLoadIdentity()
    glRasterPos2f(x, y)
    for i in text:
        glutBitmapCharacter(font, ord(i))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_grid():
    glPushMatrix()
    step = CELL
    start = -GRID_LENGTH
    end = GRID_LENGTH
    z = start
    row_toggle = 0
    while z < end:
        x = start
        toggle = row_toggle
        while x < end:
            if (toggle % 2) == 0:
                glColor3f(1.0, 1.0, 1.0)
            else:
                glColor3f(0.7, 0.5, 0.95)
            glBegin(GL_QUADS)
            glVertex3f(x,   0, z)
            glVertex3f(x+step, 0, z)
            glVertex3f(x+step, 0, z+step)
            glVertex3f(x,   0, z+step)
            glEnd()
            x += step
            toggle += 1
        z += step
        row_toggle += 1
    glPopMatrix()

def draw_boundaries():
    t = 20.0   # thickness
    h = 40.0   # height
    L = GRID_LENGTH*2.0

    # +Z (cyan)
    glPushMatrix()
    glTranslatef(0, h*0.5, GRID_LENGTH + t*0.5)
    glScalef(L, h, t)
    glColor3f(0.0, 1.0, 1.0)
    glutSolidCube(1)
    glPopMatrix()

    # -Z (green)
    glPushMatrix()
    glTranslatef(0, h*0.5, -GRID_LENGTH - t*0.5)
    glScalef(L, h, t)
    glColor3f(0.0, 0.9, 0.3)
    glutSolidCube(1)
    glPopMatrix()

    # +X (blue)
    glPushMatrix()
    glTranslatef(GRID_LENGTH + t*0.5, h*0.5, 0)
    glScalef(t, h, L)
    glColor3f(0.1, 0.3, 1.0)
    glutSolidCube(1)
    glPopMatrix()

    # -X (blue-green)
    glPushMatrix()
    glTranslatef(-GRID_LENGTH - t*0.5, h*0.5, 0)
    glScalef(t, h, L)
    glColor3f(0.2, 0.9, 0.8)
    glutSolidCube(1)
    glPopMatrix()


COL_HEAD  = (0.05, 0.05, 0.05)   # black head
COL_SKIN  = (1.00, 0.90, 0.85)   # skin 
COL_TORSO = (0.37, 0.55, 0.33)   # olive torso
COL_LEG   = (0.10, 0.20, 0.95)   # blue legs
COL_GUN   = (0.60, 0.60, 0.62)   # gun body gray


_PLAYER_Y = 40.0  # base height 

# reuse one quadric (faster, fewer leaks)
quadric = gluNewQuadric()

def _set_rgb(c): 
    glColor3f(c[0], c[1], c[2])

def _cube(sx, sy, sz):
    glPushMatrix()
    glScalef(sx, sy, sz)
    glutSolidCube(1.0)
    glPopMatrix()

def _sphere(r, slices=20, stacks=16):
    gluSphere(quadric, r, slices, stacks)

def _cyl(r, h, slices=14):
    # axis = +Z; rotate to +X or +Y in caller as needed
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)  # make cylinder’s axis along +Y -> +Z (top is +Y originally)
    gluCylinder(quadric, r, r, h, slices, 2)
    glPopMatrix()

def draw_player(px, pz, yaw_deg, dead=False):
    
    glPushMatrix()
    glTranslatef(px, _PLAYER_Y, pz)
    if dead:
        glRotatef(90, 1, 0, 0)  # lie down on the ground 
    glRotatef(yaw_deg, 0, 1, 0)

    # (olive cuboid)
    glPushMatrix()
    glTranslatef(0.0, 45.0, 0.0)     
    _set_rgb(COL_TORSO)
    _cube(45.0, 70.0, 30.0)          # width, height, depth
    glPopMatrix()

    # HEAD (black sphere) -----
    glPushMatrix()
    glTranslatef(0.0, 45.0 + 56.0, 0.0)  # just above torso
    _set_rgb(COL_HEAD)
    _sphere(22.0)
    glPopMatrix()

    # LEGS 
    # left leg
    glPushMatrix()
    _set_rgb(COL_LEG)
    glTranslatef(-12.0, 5.0, 6.0)   # upper segment
    _cube(36.0, 35.0, 26.0)
    glTranslatef(0.0, -30, 0.0)   # lower, thinner segment to look tapered
    _cube(18.0, 38.0, 11.0)
    glPopMatrix()
    # right leg
    glPushMatrix()
    _set_rgb(COL_LEG)
    glTranslatef( 12.0, 5.0, 6.0)
    _cube(36.0, 35.0, 26.0)
    glTranslatef(0.0, -30.0, 0.0)
    _cube(18.0, 38.0, 11.0)
    glPopMatrix()

    # arms sit a little below head and push forward along +Z to match top/side view
    arm_y = 55.0 + 0.0
    arm_len = 48.0
    arm_r = 10.0
    hand_r = 2.0

    # left arm
    glPushMatrix()
    glTranslatef(-23.0, arm_y, 0.0)   # shoulder pivot
    glRotatef(90, 1, 0, 0)            # point along +Z
    _set_rgb(COL_SKIN); _cyl(arm_r, arm_len)
    glTranslatef(0.0, 0.0, arm_len)
    _sphere(hand_r)                   # hand
    glPopMatrix()

    # right arm
    glPushMatrix()
    glTranslatef( 23.0, arm_y, 0.0)
    glRotatef(90, 1, 0, 0)
    _set_rgb(COL_SKIN); _cyl(arm_r, arm_len)
    glTranslatef(0.0, 0.0, arm_len)
    _sphere(hand_r)
    glPopMatrix()


    # long thin cuboid centered at chest height, extruding along +Z
    glPushMatrix()
    glTranslatef(0.0, 45.0 + 5.0, 0.0)
    _set_rgb(COL_GUN)
    glTranslatef(0.0, 0.0, 60.0)   # shift forward so most length is in front
    _cube(18.0, 12.0, 120.0)
   
    
    glPopMatrix()

    glPopMatrix()


def draw_bullet(b):
    glPushMatrix()
    glTranslatef(b.x, b.y, b.z)
    glRotatef(b.yaw, 0,1,0)
    glColor3f(1.0, 0.0, 0.0)
    glScalef(10, 10, 28)
    glutSolidCube(1)
    glPopMatrix()
def draw_enemy(e):
    t = time.time()
    pulse = 1.0 + 0.15 * sin(ENEMY_PULSE_W*(t + e.phase))
    r1 = 22 * pulse
    r2 = 14 * pulse
    glPushMatrix()
    glTranslatef(e.x, r1, e.z)
    glColor3f(0.9, 0.2, 0.15)
    gluSphere(gluNewQuadric(), r1, 20, 16)
    glTranslatef(0, r1 + r2*0.8, 0)
    glColor3f(0.05, 0.05, 0.05)
    gluSphere(gluNewQuadric(), r2, 20, 16)
    glPopMatrix()

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    fov = 75.0 if first_person else fovY
    gluPerspective(75, ASPECT, 0.1, 4000.0)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        
        dx, dz = dir_yaw(player.yaw)

    
        # BEHIND the gun 
        head_y = PLAYER_Y + 60.0
        eye_x = player.x + dx * 50.0
        eye_y = PLAYER_Y + 35.0
        eye_z = player.z +dz * 30.0

        # look FAR ahead along +forward
        cen_x = player.x + dx * 200.0
        cen_y = eye_y + 35.0
        cen_z = player.z + dz * 200.0

        gluLookAt(eye_x, head_y, eye_z,  cen_x, head_y, cen_z,  0.0, 1.0, 1.0)

    else:
        # Third-person orbit camera 
        r = 1000.0
        ang = radians(camera_position[0])
        eye = (r*cos(ang), camera_position[1], r*sin(ang))
        gluLookAt(eye[0], eye[1], eye[2],  0, 0, 0,  0, 1, 0)

   


last_time = time.time()

def update(dt):
    global bullets
    if player.dead:
        return

    # movement
    move = 0.0
    if player.hW: move += PLAYER_SPEED
    if player.hS: move -= PLAYER_SPEED

    strafe = 0.0
    if player.hA: strafe -= STRAFE_SPEED   # A = left
    if player.hD: strafe += STRAFE_SPEED   # D = right

    # rotation via X
    if player.hX:
        player.yaw = (player.yaw + TURN_SPEED*dt) % 360.0

    # Apply movement in facing & left-right directions
    if move != 0.0 or strafe != 0.0:
        fdx, fdz = dir_yaw(player.yaw)
        ldx, ldz = left_yaw(player.yaw)
        player.x += fdx*move*dt + ldx*strafe*dt
        player.z += fdz*move*dt + ldz*strafe*dt
        pad = 40
        player.x = max(-GRID_LENGTH+pad, min(GRID_LENGTH-pad, player.x))
        player.z = max(-GRID_LENGTH+pad, min(GRID_LENGTH-pad, player.z))

    # cooldown
    if player.cooldown > 0.0:
        player.cooldown = max(0.0, player.cooldown - dt)

    # cheat behaviour: spin & auto-fire when an enemy is in line of sight
    if cheat_mode:
        player.yaw = (player.yaw + CHEAT_SPIN_SPEED*dt) % 360.0
        if enemy_in_los() is not None:
            try_fire()

    # enemies 
    for e in enemies:
        dx = player.x - e.x
        dz = player.z - e.z
        d = max(1e-4, sqrt(dx*dx + dz*dz))
        e.x += ENEMY_SPEED * (dx/d) * dt
        e.z += ENEMY_SPEED * (dz/d) * dt
        e.x = max(-GRID_LENGTH+30, min(GRID_LENGTH-30, e.x))
        e.z = max(-GRID_LENGTH+30, min(GRID_LENGTH-30, e.z))

    # bullets advance & test
    keep = []
    for b in bullets:
        dx, dz = dir_yaw(b.yaw)
        b.x += dx * BULLET_SPEED * dt
        b.z += dz * BULLET_SPEED * dt
        b.ttl -= dt
        if bullet_hit(b):
            continue
        if b.ttl <= 1.5 or abs(b.x) > GRID_LENGTH  or abs(b.z) > GRID_LENGTH:
            player.missed += 1
            print(f"Bullet missed: {player.missed}")
            check_game_over()
            continue
        keep.append(b)
    bullets = keep

    # player/enemy contact
    for e in enemies:
        dx = player.x - e.x
        dz = player.z - e.z
        if dx*dx + dz*dz <= PLAYER_HIT_R*PLAYER_HIT_R:
            player.life -= 1
            print(f"Remaining Player Life: {player.life}")
            e.x, e.z = Enemy._spawn()
            check_game_over()
            if player.dead:
                break

def try_fire():
    if player.cooldown <= 0.0 and not player.dead:
        dx, dz = dir_yaw(player.yaw)
        x = player.x + dx*90
        y = PLAYER_Y + 55
        z = player.z + dz*90
        bullets.append(Bullet(x, y, z, player.yaw))
        player.cooldown = FIRE_COOLDOWN
        print("Player Bullet Fired!")

def bullet_hit(b):
    for i, e in enumerate(enemies):
        dx = b.x - e.x
        dz = b.z - e.z
        if dx*dx + dz*dz <= ENEMY_HIT_R*ENEMY_HIT_R:
            player.score += 1
            enemies[i] = Enemy()
            return True
    return False

def check_game_over():
    if player.life <= 0 or player.missed >= 10:
        player.dead = True

def enemy_in_los():
    dxg, dzg = dir_yaw(player.yaw)
    best, bestang = None, 999.0
    for e in enemies:
        dx = e.x - player.x
        dz = e.z - player.z
        d = max(1e-5, sqrt(dx*dx + dz*dz))
        ux, uz = dx/d, dz/d
        dot = max(-1.0, min(1.0, dxg*ux + dzg*uz))
        ang = abs(atan2(sqrt(max(0.0, 1.0-dot*dot)), dot)) * 180.0/pi
        if ang < 7.0 and ang < bestang:
            best, bestang = e, ang
    return best

def keyboardListener(key, x, y):
    global cheat_mode, cheat_auto_follow
    if key in (b'w', b'W'): player.hW = True
    elif key in (b's', b'S'): player.hS = True
    elif key in (b'a', b'A'): player.hA = True   
    elif key in (b'd', b'D'): player.hD = True  
    elif key in (b'x', b'X'): player.hX = True   
    elif key in (b'c', b'C'):
        cheat_mode = not cheat_mode
    elif key in (b'v', b'V'):
        cheat_auto_follow = not cheat_auto_follow
    elif key in (b'r', b'R'):
        if player.dead: restart()

def keyboardUpListener(key, x, y):
    if key in (b'w', b'W'): 
        player.hW = False
    elif key in (b's', b'S'): player.hS = False
    elif key in (b'a', b'A'): player.hA = False
    elif key in (b'd', b'D'): player.hD = False
    elif key in (b'x', b'X'): player.hX = False

def specialKeyListener(key, x, y):
    if key == GLUT_KEY_LEFT:
        camera_position[0] -= 2.0
    elif key == GLUT_KEY_RIGHT:
        camera_position[0] += 2.0
    elif key == GLUT_KEY_UP:
        camera_position[1] = min(900.0, camera_position[1] + 10.0)
    elif key == GLUT_KEY_DOWN:
        camera_position[1] = max(120.0, camera_position[1] - 10.0)

def mouseListener(button, state, x, y):
    global first_person
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        try_fire()
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        first_person = not first_person
        

def idle():
    global last_time
    now = time.time()
    dt = now - last_time
    if dt > 0.2:
        dt = 0.016  
    last_time = now
    update(dt)
    glutPostRedisplay()

def setupCamera_and_clear():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
    setupCamera()

def showScreen():
    setupCamera_and_clear()
    draw_grid()
    draw_boundaries()

    if not player.dead:
        # Draw normal gameplay 
        for e in enemies:
            draw_enemy(e)
        for b in bullets:
            draw_bullet(b)
      
        # inside display:
        draw_player(player.x, player.z, player.yaw, dead=player.dead)
        draw_text(16, WINDOW_HEIGHT-26, f"Player Life Remaining: {player.life}")
        draw_text(16, WINDOW_HEIGHT-52, f"Game Score: {player.score}")
        draw_text(16, WINDOW_HEIGHT-78, f"Player Bullet Missed: {player.missed}")
    else:
        
        
       # inside display:
        draw_player(player.x, player.z, player.yaw, dead=player.dead)


        # Game Over message
        draw_text(240, WINDOW_HEIGHT-26, f"Game is over. Your score is {player.score}.")
        draw_text(240, WINDOW_HEIGHT-52, 'Press "R" to Restart the Game')

    glutSwapBuffers()


def restart():
    global enemies, bullets, cheat_mode, first_person
    player.x = 0.0; player.z = 0.0; player.yaw = 0.0
    player.life = 5; player.score = 0; player.missed = 0
    player.dead = False; player.cooldown = 0.0
    player.hW = player.hS = player.hA = player.hD = player.hX = False
    bullets = []
    enemies = [Enemy() for _ in range(ENEMY_COUNT)]
    cheat_mode = False
    first_person = False


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - 3D Game")

    glEnable(GL_DEPTH_TEST)
   
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutKeyboardUpFunc(keyboardUpListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


main()
