from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math

# Window 
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Game state
class GameState:
    def __init__(self):
        self.playing = True
        self.game_over = False
        self.paused = False
        self.score = 0
        self.last_time = time.time()
        
    def reset(self):
        self.playing = True
        self.game_over = False
        self.paused = False
        self.score = 0
        self.last_time = time.time()
class Diamond:
    def __init__(self):
        self.x = random.randint(50, WINDOW_WIDTH - 50)
        self.y = WINDOW_HEIGHT - 50 #above position
        self.size = 15
        base_speed = 50
        speed_increase = 20 #speed control 
        self.speed = base_speed + (game_state.score * speed_increase) #speed increases with score
        self.color = self.random_color()
        
    def random_color(self):
        colors = [
            (1.0, 0.0, 1.0),  
            (0.0, 1.0, 1.0),  
            (1.0, 1.0, 0.0), 
            (0.0, 1.0, 0.0),  
            (1.0, 0.5, 0.0), 
        ]
        return random.choice(colors)
    
    
    def update(self, delta_time, speed): #moving diamond
        if not game_state.paused and not game_state.game_over:
           
            current_speed = self.speed * speed
            self.y -= current_speed * delta_time #decrease the vertical position
    
    def get_aabb(self):
        return {
            'x': self.x - self.size,
            'y': self.y - self.size,
            'width': self.size * 2,
            'height': self.size * 2
        }

class Catcher:
    def __init__(self):
        self.x = WINDOW_WIDTH // 2
        self.y = 30
        self.width = 130
        self.height = 20
        base_speed = 100
        speed_boost = 70  #  boost per diamond 
        self.speed = base_speed + (game_state.score * speed_boost)
        
    def update_speed(self):
        base_speed = 220
        speed_boost = 70
        self.speed = base_speed + (game_state.score * speed_boost)
        
    def move_left(self, delta_time):
        if not game_state.paused and not game_state.game_over:
            self.x -= self.speed * delta_time
            if self.x - self.width // 2 < 0: #ensuring not to go out of the window
                self.x = self.width // 2
    
    def move_right(self, delta_time):
        if not game_state.paused and not game_state.game_over:
            self.x += self.speed * delta_time
            if self.x + self.width // 2 > WINDOW_WIDTH:
                self.x = WINDOW_WIDTH - self.width // 2
    
    def get_aabb(self): #sqaure box, collision detection
        return {
            'x': self.x - self.width // 2,
            'y': self.y - self.height // 2,
            'width': self.width,
            'height': self.height}

game_state = GameState()
diamond = Diamond()
catcher = Catcher()
keys_pressed = {'left': False, 'right': False}
def draw_diamond(diamond):
    glColor3f(*diamond.color)
   
    size = diamond.size
    x, y = diamond.x, diamond.y
    
    # Top to right
    draw_line(x, y + size, x + size, y)
    # Right to bottom
    draw_line(x + size, y, x, y - size)
    # Bottom to left
    draw_line(x, y - size, x - size, y)
    # Left to top
    draw_line(x - size, y, x, y + size)


def find_zone(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    
    if abs(dx) >= abs(dy):
        if dx > 0 and dy >= 0:
            return 0
        elif dx <= 0 and dy > 0:
            return 3
        elif dx < 0 and dy <= 0:
            return 4
        else:  # dx >= 0 and dy < 0
            return 7
    else:
        if dx > 0 and dy > 0:
            return 1
        elif dx <= 0 and dy > 0:
            return 2
        elif dx < 0 and dy < 0:
            return 5
        else:  
            return 6

def convert_to_zone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return y, -x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return -y, x
    elif zone == 7:
        return x, -y

def convert_from_zone0(x, y, zone):
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return -y, x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return y, -x
    elif zone == 7:
        return x, -y

def midpoint_line(x1, y1, x2, y2):
    points = []
    
    # Find zone and convert to zone 0
    zone = find_zone(x1, y1, x2, y2)
    x1_t0, y1_t0 = convert_to_zone0(x1, y1, zone)
    x2_t0, y2_t0 = convert_to_zone0(x2, y2, zone)
    if x1_t0 > x2_t0:
        x1_t0, y1_t0, x2_t0, y2_t0 = x2_t0, y2_t0, x1_t0, y1_t0 #expect left to right
    
    dx = x2_t0 - x1_t0
    dy = y2_t0 - y1_t0
    
    d = 2 * dy - dx
    inc_e = 2 * dy
    inc_ne = 2 * (dy - dx)
    
    x, y = x1_t0, y1_t0
    
    for i in range(dx + 1):
        original_x, original_y = convert_from_zone0(x, y, zone)    # 0 to original
        points.append((original_x, original_y))
        
        if d > 0:
            d += inc_ne
            y += 1
        else:
            d += inc_e
        x += 1
    
    return points

def draw_line(x1, y1, x2, y2):
    points = midpoint_line(int(x1), int(y1), int(x2), int(y2))
    glBegin(GL_POINTS)
    for x, y in points:
        glVertex2f(x, y)
    glEnd()

def draw_catcher(catcher):
    if game_state.game_over:
        glColor3f(1.0, 0.0, 0.0)  # Red when game over
    else:
        glColor3f(1.0, 1.0, 1.0)  # White 
    w = catcher.width // 2
    h = catcher.height // 2
    x, y = catcher.x, catcher.y
    draw_line(x - w + 15, y - h, x + w - 15, y - h)
    draw_line(x - w + 15, y - h, x - w, y + h)
    draw_line(x + w - 15, y - h, x + w, y + h)
    draw_line(x - w, y + h, x + w, y + h)

def draw_button(x, y, width, height, color, button_type):
    glColor3f(*color)
    dx, dy= x + width // 2, y + height // 2
    
    if button_type == "restart":  
        draw_line(dx - 10, dy, dx + 8, dy)     
        draw_line(dx - 10, dy, dx - 5, dy+ 5)
        draw_line(dx - 10, dy, dx - 5, dy- 5)
        
    elif button_type == "play_pause":
        if game_state.paused:  
            draw_line(dx - 8, dy- 8, dx - 8, dy+ 8)
            draw_line(dx - 8, dy- 8, dx + 8, dy)
            draw_line(dx - 8, dy+ 8, dx + 8, dy)
        else:  
            draw_line(dx - 5, dy- 8, dx - 5, dy+ 8)
            draw_line(dx - 3, dy- 8, dx - 3, dy+ 8)
            draw_line(dx + 3, dy- 8, dx + 3, dy+ 8)
            draw_line(dx + 5, dy- 8, dx + 5, dy+ 8)
            
    elif button_type == "exit": 
        draw_line(dx - 8, dy- 8, dx + 8, dy+ 8)
        draw_line(dx - 8, dy+ 8, dx + 8, dy- 8)

def draw_buttons():
    button_width, button_height = 60, 40
    button_y = WINDOW_HEIGHT - 40
  
  
    draw_button(35, button_y, button_width, button_height, (0.0, 0.8, 0.8), "restart")
   
    center_x = WINDOW_WIDTH // 2 - button_width // 2
    draw_button(center_x, button_y, button_width, button_height, (1.0, 0.75, 0.0), "play_pause")    
    draw_button(WINDOW_WIDTH - 90, button_y, button_width, button_height, (1.0, 0.0, 0.0), "exit")


def aabb_collision(box1, box2): #collsion detect , collision with sqaure box 
    return (box1['x'] < box2['x'] + box2['width'] and
            box1['x'] + box1['width'] > box2['x'] and
            box1['y'] < box2['y'] + box2['height'] and
            box1['y'] + box1['height'] > box2['y'])


def check_collision():
    if aabb_collision(diamond.get_aabb(), catcher.get_aabb()):
        return True
    return False

def update_game():
    global diamond
    
    current_time = time.time()
    delta_time = current_time - game_state.last_time #change of time, control the speed of falling diamond after every respawn, also catcher
    game_state.last_time = current_time
    if keys_pressed['left']:
        catcher.move_left(delta_time)
    if keys_pressed['right']:
        catcher.move_right(delta_time)
    
    if not game_state.game_over and not game_state.paused:
      
        time_multiplier = 1.0 + (game_state.score * 0.15)
        diamond.update(delta_time, time_multiplier)
        if check_collision():
            game_state.score += 1
            print(f"Score: {game_state.score} ")
            diamond = Diamond()  # New diamond new speed
            catcher.update_speed()
     
        elif diamond.y < -diamond.size:
            game_state.game_over = True
            print(f"Game Over! Final Score: {game_state.score}")


def display():
    glClear(GL_COLOR_BUFFER_BIT)

    if not game_state.game_over or game_state.paused:
        draw_diamond(diamond)
    
    draw_catcher(catcher)
    draw_buttons()
    
    glutSwapBuffers()

def reshape(width, height):
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)
    glMatrixMode(GL_MODELVIEW)

def special_key_down(key, x, y):
    if key == GLUT_KEY_LEFT:
        keys_pressed['left'] = True
    elif key == GLUT_KEY_RIGHT:
        keys_pressed['right'] = True
def special_key_up(key, x, y):
    if key == GLUT_KEY_LEFT:
        keys_pressed['left'] = False
    elif key == GLUT_KEY_RIGHT:
        keys_pressed['right'] = False

def mouse_click(button, state, x, y):
    global diamond
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        y = WINDOW_HEIGHT - y
        
        button_width, button_height = 60, 40
        button_y = WINDOW_HEIGHT - 50
        if 30 <= x <= 90 and button_y <= y <= button_y + button_height:
            game_state.reset()
            diamond = Diamond()  # Reset diamond 
            catcher.update_speed()  # Reset catcher
            print("Starting Over")
        center_x = WINDOW_WIDTH // 2 - button_width // 2
        if center_x <= x <= center_x + button_width and button_y <= y <= button_y + button_height:
            if not game_state.game_over:
                game_state.paused = not game_state.paused
        elif WINDOW_WIDTH - 90 <= x <= WINDOW_WIDTH - 30 and button_y <= y <= button_y + button_height:
            print(f"Goodbye! Final Score: {game_state.score}")
            glutLeaveMainLoop()

def idle():
    update_game()
    glutPostRedisplay()

def init():
    glClearColor(0.0, 0.0, 0.0, 1.0)  
    glPointSize(2.0)

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Catch the Diamonds!")
    
    init()
    
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutSpecialFunc(special_key_down)
    glutSpecialUpFunc(special_key_up)
    glutMouseFunc(mouse_click)
    glutIdleFunc(idle) 
    
    print("Game Controls:")
    
    glutMainLoop()


main()