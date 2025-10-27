from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math
######task 1###########

'''rain_angle = 0.0  
angle_step = math.radians(3)  # 3 degrees per key press
angle_limit = math.radians(100)  # max left/right tilt


# Global variables
rain = []

background = 0.0  # 0 = night, 1 = day
is_frozen = False
drops=[]
x_d=0.01  # Horizontal drift for raindrops

def initRain():
    global rain
    rain = []
    for _ in range(100):
        x = random.uniform(-1.20, 1.2)
        y = random.uniform(-0.8, 1.5)
        
        length = random.uniform(0.05, 0.15)  # Add a random length for each drop
        rain.append([x, y, length])

def drawGround():
    glColor3f(0.3, 0.3, 0.1)  # Brown ground
    glBegin(GL_QUADS)
    glVertex2f(-1.0, -1.0)
    glVertex2f(-1.0, 0.45)
    glVertex2f(10.0, 0.45)
    glVertex2f(1.0, -1.0)
    glEnd()

def drawTrees():
    glColor3f(0.0, 1.0, 0.1)
    for i in range(-8, 10):
        x = i * 0.12
        glBegin(GL_TRIANGLES)
        glVertex2f(x - 0.06, 0.2)
        glVertex2f(x + 0.06, 0.2)
        glVertex2f(x, 0.4)
        glEnd()

def drawHouseBody():
    glColor3f(1.0, 0.95, 0.85)  # Cream color
    glBegin(GL_QUADS)
    glVertex2f(-0.4, -0.4)
    glVertex2f(-0.4, 0.2)
    glVertex2f(0.4, 0.2)
    glVertex2f(0.4, -0.4)
    glEnd()

def drawRoof():
    glColor3f(0.2, 0.0, 0.6)  # blue
    glBegin(GL_TRIANGLES)
    glVertex2f(-0.5, 0.2)
    glVertex2f(0.5, 0.2)
    glVertex2f(0.0, 0.6)
    glEnd()

def drawDoor():
    glColor3f(0.2, 0.5, 1.0)  # Blue door
    glBegin(GL_QUADS)
    glVertex2f(-0.08, -0.4)
    glVertex2f(-0.08, 0.0)
    glVertex2f(0.08, 0.0)
    glVertex2f(0.08, -0.4)
    glEnd()

    glColor3f(0.0, 0.0, 0.0)
    glPointSize(5)
    glBegin(GL_POINTS)
    glVertex2f(0.02, -0.2)
    glEnd()

def drawWindows():
    for offset in [-0.25, 0.25]:
        # Window square
        glColor3f(0.2, 0.5, 1.0)
        glBegin(GL_QUADS)
        glVertex2f(offset - 0.11, -0.11)
        glVertex2f(offset - 0.11, 0.11)
        glVertex2f(offset + 0.11, 0.11)
        glVertex2f(offset + 0.11,- 0.11)
        glEnd()
        # Cross lines
        glColor3f(0.0, 0.0, 0.0)
        glBegin(GL_LINES)
        glVertex2f(offset, -0.11)
        glVertex2f(offset, 0.11)
        glVertex2f(offset - 0.11, 0.0)
        glVertex2f(offset + 0.11, 0.00)
        glEnd()

def drawRain():
    glColor3f(0.4, 0.7, 1.0)  # Light blue rain
    glLineWidth(1)   
    glBegin(GL_LINES)

    for drop in rain:
        x, y, length = drop
        dx = length*math.sin(rain_angle)
        dy = length*math.cos(rain_angle)
        glVertex2f(x, y)
        glVertex2f(x + dx, y - dy)
            # End of the raindrop (vertical)
    glEnd()

def updaterain():
    speed = 0.03 # drop speed
    for drop in rain:
        dx = speed * math.sin(rain_angle)
        dy = speed * math.cos(rain_angle)
        drop[0] += dx
        drop[1] -= dy

        if drop[1] < -1.2 or drop[0] < -1.5 or drop[0] > 1.5:
            drop[0] = random.uniform(-1.0, 1.2)
            drop[1] = random.uniform(0.10, 1.5)
def display():
    if not is_frozen:
        updaterain()
    
    glClear(GL_COLOR_BUFFER_BIT)
    glClearColor(background, background, background + 0.01, 1.0)
    glLoadIdentity()
    drawGround()
    drawTrees()
    drawRoof()
    drawHouseBody()
    drawDoor()
    drawWindows()
    drawRain()
    glutSwapBuffers()

def specialKeypressed(key, x, y):
    global rain_angle
    if key == GLUT_KEY_LEFT:
        rain_angle -= angle_step
        if rain_angle < -angle_limit:
            rain_angle = -angle_limit
    elif key == GLUT_KEY_RIGHT:
        rain_angle += angle_step
        if rain_angle > angle_limit:
            rain_angle = angle_limit
    elif key == GLUT_KEY_UP:
        rain_angle = 0.0  # reset to vertical


def keyboard(key, x, y):
    global background
    if key == b'd':  # Day
        if background < 1.0:
            background += 0.05
    elif key == b'n':  # Night
        if background > 0.0:
            background -= 0.05
    elif key == b' ':  # Freeze/unfreeze
        is_frozen = not is_frozen
    


def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
    glutInitWindowSize(800, 600)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 1: House in Rain ")
    initRain()
    updaterain()
    glutDisplayFunc(display)
    glutSpecialFunc(specialKeypressed)
    glutKeyboardFunc(keyboard)
    glutIdleFunc(display)
    glutMainLoop()

main()'''

##########task 2##########
WIDTH, HEIGHT = 800, 600
COLOR_BOX = (0, 0, 0)  # Background color
Widthpoint = 7
Speedpoint = 2

points = []  
freeze = False
blink = False
def generate_points(z):
    x, y = z
    dx = random.choice([-1, 1])
    dy = random.choice([-1, 1])
    color = (random.random(), random.random(), random.random())
    points.append([x, y, dx, dy, color])

def draw_points():
    glPointSize(Widthpoint)
    
    for point in points:
        #x, y, dx, dy, color = point
        if blink and time.time() % 1 > 0.5:  # Blink off
            glColor3f(*COLOR_BOX)
        else:  # Blink on
            glColor3f(*point[4])
        glBegin(GL_POINTS)
        glVertex2f(point[0], point[1])
        glEnd()


def update_points():
    if freeze:
        return
    for point in points:
     if not freeze:
        point[0] += point[2] * Speedpoint
        point[1] += point[3] * Speedpoint

        if point[0] >= WIDTH//2 or point[0] <= -WIDTH//2:
            point[2] *= -1
        if point[1] >= HEIGHT//2 or point[1] <= -HEIGHT//2:
            point[3] *= -1

def display_2():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    draw_points()
    glutSwapBuffers()

def animate_2():
    update_points()
    glutPostRedisplay()

def keyboard_2(key, x, y):
    global freeze
    if key == b' ':
        freeze = not freeze

def special_keys_2(key, x, y):
    global Speedpoint
    if freeze:
        return
    if key == GLUT_KEY_UP:
        Speedpoint += 0.5
    elif key == GLUT_KEY_DOWN:
        Speedpoint-=( 0.5)

def mouse_click_2(button, state, x, y):
    global blink
 
    ogl_x = x - WIDTH // 2
    ogl_y = ( y) - HEIGHT // 2

    if button == GLUT_RIGHT_BUTTON and state == GLUT_UP:

        generate_points((ogl_x, ogl_y))
    elif button == GLUT_LEFT_BUTTON:
        blink = not blink

def init():
    glClearColor(*COLOR_BOX, 1.0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-WIDTH//2, WIDTH//2, -HEIGHT//2, HEIGHT//2)
    glMatrixMode(GL_MODELVIEW)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIDTH, HEIGHT)
    glutCreateWindow(b"Amazing Box")
    init()
    glutDisplayFunc(display_2)
    glutIdleFunc(animate_2)
    glutKeyboardFunc(keyboard_2)
    glutSpecialFunc(special_keys_2)
    glutMouseFunc(mouse_click_2)
    glutMainLoop()

main()