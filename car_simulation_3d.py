from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import time
import random
import math
# Camera variables
camera_pos = [0, 500, 500]
camera_angle = 0
camera_mode = "THIRD"  
# Game variables
game_state = "MENU"
score = 0
lives = 3
timer = 60 # time in seconds
start_time = 0
difficulty = "MEDIUM"  # there are EASY, MEDIUM & HARD modes
cheat_mode = False
# Car variables
car_x = 0
car_y = 0
car_z = 40
car_angle = 0  # Angle calculated in degrees 
car_speed = 0
car_max_speed = 8
car_acceleration = 0.8
car_deceleration = 0.9
car_turn_speed = 3.5
car_color_index = 0
car_colors = [
    (1, 0, 0),  # Red
    (0, 0, 1),  # Blue
    (0, 1, 0),  # Green
    (1, 1, 0)   # Yellow
]
car_color_names = ["Red", "Blue", "Green", "Yellow"]
# Collectibles
collectibles = []  # Yellow cubes have 10 points
bonus_collectibles = []  # Gold cylinders have 50 points
# Obstacles
obstacles = []  # Red pyramids costs 1 life each
# Cheat mode variables
cheat_target = None  # Currently collectible
# Difficulty settings (depends on obstacles)
difficulty_settings = {
    "EASY": {"timer": 90, "collectibles": 5, "bonus": 2, "speed": 6, "obstacles": 3},
    "MEDIUM": {"timer": 60, "collectibles": 8, "bonus": 3, "speed": 8, "obstacles": 6},
    "HARD": {"timer": 45, "collectibles": 12, "bonus": 4, "speed": 10, "obstacles": 9}
}

fovY = 90
GRID_LENGTH = 600
# Key states for movement
key_states = {
    b'w': False, b'W': False,
    b's': False, b'S': False,
    b'a': False, b'A': False,
    b'd': False, b'D': False,
    b' ': False  # for brake
}
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, color=(1, 1, 1)):
    glColor3f(*color)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
def draw_menu_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    draw_text(x, y, text, font, (0, 0, 0))
def init_collectibles():
    global collectibles, bonus_collectibles, obstacles
    settings = difficulty_settings[difficulty]
    collectibles = []
    for i in range(settings["collectibles"]):
        x = random.randint(-500, 500)
        y = random.randint(-500, 500)
        while abs(x) < 100 and abs(y) < 100:
            x = random.randint(-500, 500)
            y = random.randint(-500, 500)
        collectibles.append([x, y, 30, True])
    bonus_collectibles = []
    for i in range(settings["bonus"]):
        x = random.randint(-500, 500)
        y = random.randint(-500, 500)
        while abs(x) < 100 and abs(y) < 100:
            x = random.randint(-500, 500)
            y = random.randint(-500, 500)
        bonus_collectibles.append([x, y, 30, True])  
    # Initialize obstacles
    obstacles = []
    for i in range(settings["obstacles"]):
        x = random.randint(-500, 500)
        y = random.randint(-500, 500)
        while (abs(x) < 150 and abs(y) < 150):
            x = random.randint(-500, 500)
            y = random.randint(-500, 500)
        obstacles.append([x, y, 0, True])  
def draw_hud():
    if game_state == "PLAYING":
        elapsed = time.time() - start_time
        remaining = max(0, timer - int(elapsed))
        # White text for normal HUD displaY
        draw_text(10, 770, f"Score: {score}", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(10, 740, f"Lives: {lives}", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(10, 710, f"Time: {remaining}s", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(10, 680, f"Difficulty: {difficulty}", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(10, 650, f"Speed: {abs(int(car_speed * 10))}", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(10, 620, f"View: {camera_mode}", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        if cheat_mode:
            # Red text for cheat mode warning
            draw_text(750, 770, "AUTO-COLLECT ON!", GLUT_BITMAP_HELVETICA_18, (1, 0, 0))
            # White text for cheat instructions
            draw_text(750, 740, "Press V to disable", GLUT_BITMAP_HELVETICA_12, (1, 1, 1))
        # Instructions FOR white text
        draw_text(10, 50, "W: Forward | S: Backward | A/D: Turn | SPACE: Brake | J/K/L: Camera | V: Auto-Collect", GLUT_BITMAP_HELVETICA_12, (1, 1, 1))
def draw_menu():
    # Title bold and black
    draw_menu_text(350, 600, "3D CAR GAME", GLUT_BITMAP_TIMES_ROMAN_24)
   # Menu options FOR black text
    draw_menu_text(300, 500, "Press 'P' to Play", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(300, 450, "Press 'C' to Change Car Color", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(300, 400, f"Current Color: {car_color_names[car_color_index]}", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(300, 350, "Press '1' for Easy", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(300, 320, "Press '2' for Medium", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(300, 290, "Press '3' for Hard", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(300, 240, f"Current Difficulty: {difficulty}", GLUT_BITMAP_HELVETICA_18)
    draw_menu_text(200, 150, "Controls: W=Forward, S=Backward, A/D=Turn, Space=Brake", GLUT_BITMAP_HELVETICA_12)
    draw_menu_text(200, 120, "J=1st Person, K=3rd Person, L=Top View", GLUT_BITMAP_HELVETICA_12)
    draw_menu_text(200, 90, "Press V during game for AUTO-COLLECT cheat!", GLUT_BITMAP_HELVETICA_12)
    # Add obstacle warning  - FOR black text
    draw_menu_text(200, 60, "Avoid RED OBSTACLES - they cost 1 life!", GLUT_BITMAP_HELVETICA_12)
    # Draw car preview
    glPushMatrix()
    glTranslatef(0, 0, 200)
    glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.05, 0, 0, 1)
    glColor3f(*car_colors[car_color_index])
    # Car body
    glPushMatrix()
    glScalef(1, 1.5, 0.5)
    glutSolidCube(80)
    glPopMatrix()
    # Car roof
    glPushMatrix()
    glTranslatef(0, 0, 30)
    glScalef(0.7, 1, 0.4)
    glutSolidCube(80)
    glPopMatrix()
    glPopMatrix()
def draw_win_screen():
    draw_text(400, 400, "YOU WIN!", GLUT_BITMAP_TIMES_ROMAN_24, (0, 0, 0))
    draw_text(350, 350, f"Final Score: {score}", GLUT_BITMAP_HELVETICA_18, (0, 0, 0))
    draw_text(300, 300, "Press 'R' to Restart", GLUT_BITMAP_HELVETICA_18, (0, 0, 0))
    draw_text(300, 270, "Press 'M' for Menu", GLUT_BITMAP_HELVETICA_18, (0, 0, 0))
def draw_lose_screen():
    draw_text(400, 400, "GAME OVER!", GLUT_BITMAP_TIMES_ROMAN_24, (0, 0, 0))
    draw_text(350, 350, f"Final Score: {score}", GLUT_BITMAP_HELVETICA_18, (0, 0, 0))
    draw_text(300, 300, "Press 'R' to Restart", GLUT_BITMAP_HELVETICA_18, (0, 0, 0))
    draw_text(300, 270, "Press 'M' for Menu", GLUT_BITMAP_HELVETICA_18, (0, 0, 0))
def draw_car():
    glPushMatrix()
    glTranslatef(car_x, car_y, car_z)
    glRotatef(car_angle, 0, 0, 1)
    glColor3f(*car_colors[car_color_index])
   # Car body
    glPushMatrix()
    glScalef(1, 1.5, 0.5)
    glutSolidCube(60)
    glPopMatrix()
    # Car roof
    glPushMatrix()
    glTranslatef(0, 0, 20)
    glScalef(0.7, 1, 0.4)
    glutSolidCube(60)
    glPopMatrix()
    # Front indicator (white cube)
    glPushMatrix()
    glTranslatef(0, 50, 0)
    glColor3f(1, 1, 1)
    glutSolidCube(15)
    glPopMatrix()
    if cheat_mode:
        # Draw cheat mode indicator
        glColor3f(1, 1, 0)
        glPushMatrix()
        glTranslatef(0, 0, 50)
        glutSolidSphere(15, 10, 10)
        glPopMatrix()
    glPopMatrix()
def draw_collectibles():
    #FOR Yellow cubes 10 points
    for col in collectibles:
        if col[3]:
            glPushMatrix()
            glTranslatef(col[0], col[1], col[2])
            glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.1, 0, 0, 1)
            glColor3f(1, 1, 0)
            glutSolidCube(30)
            glPopMatrix()
    # FOR Gold cylinders 50 points
    for bonus in bonus_collectibles:
        if bonus[3]:
            glPushMatrix()
            glTranslatef(bonus[0], bonus[1], 0)
            glColor3f(1, 0.84, 0)
            glRotatef(-90, 1, 0, 0)
            gluCylinder(gluNewQuadric(), 20, 20, 60, 20, 20)
            glPopMatrix()
    # Draw line to target in cheat mode
    if cheat_mode and cheat_target is not None:
        glPushMatrix()
        glColor3f(0, 1, 0)
        glLineWidth(3)
        glBegin(GL_LINES)
        glVertex3f(car_x, car_y, car_z)
        glVertex3f(cheat_target[0], cheat_target[1], cheat_target[2])
        glEnd()
        glLineWidth(1)
        glPopMatrix()
def draw_obstacles():
    for obs in obstacles:
        if obs[3]:
            glPushMatrix()
            glTranslatef(obs[0], obs[1], obs[2])
            glColor3f(1, 0, 0)  # Red color for danger
            glRotatef(glutGet(GLUT_ELAPSED_TIME) * 0.05, 0, 0, 1)
            glBegin(GL_QUADS)
            glColor3f(0.7, 0, 0)  # Darker red for base
            glVertex3f(-40, -40, 0)
            glVertex3f(40, -40, 0)
            glVertex3f(40, 40, 0)
            glVertex3f(-40, 40, 0)
            glEnd()     
            # Top - 1 quad
            glBegin(GL_QUADS)
            glColor3f(1, 0, 0)  # Bright red for top
            glVertex3f(-30, -30, 80)
            glVertex3f(30, -30, 80)
            glVertex3f(30, 30, 80)
            glVertex3f(-30, 30, 80)
            glEnd()   
            # Side PARTS
            glBegin(GL_QUADS)
            glColor3f(1, 0, 0)  # Bright red for sides   
            # Front PART
            glVertex3f(-40, -40, 0)
            glVertex3f(40, -40, 0)
            glVertex3f(30, -30, 80)
            glVertex3f(-30, -30, 80)  
            # Back PART
            glVertex3f(40, 40, 0)
            glVertex3f(-40, 40, 0)
            glVertex3f(-30, 30, 80)
            glVertex3f(30, 30, 80) 
            # Right PART
            glVertex3f(40, -40, 0)
            glVertex3f(40, 40, 0)
            glVertex3f(30, 30, 80)
            glVertex3f(30, -30, 80)
            
            # Left PART
            glVertex3f(-40, 40, 0)
            glVertex3f(-40, -40, 0)
            glVertex3f(-30, -30, 80)
            glVertex3f(-30, 30, 80)
            glEnd()
            
            glPopMatrix()

def draw_grid():
    grid_size = 50
    glPushMatrix()
    for x in range(-GRID_LENGTH, GRID_LENGTH, grid_size):
        for y in range(-GRID_LENGTH, GRID_LENGTH, grid_size):
            glBegin(GL_QUADS)
            if (x // grid_size + y // grid_size) % 2 == 0:
                glColor3f(1.0, 1.0, 1.0)
            else:
                glColor3f(0.7, 0.5, 0.95)
            glVertex3f(x, y, 0)
            glVertex3f(x + grid_size, y, 0)
            glVertex3f(x + grid_size, y + grid_size, 0)
            glVertex3f(x, y + grid_size, 0)
            glEnd()

    height = 50
    wall_thickness = 5
    glColor3f(0.0, 0.0, 1.0)
    glPushMatrix()
    glTranslatef(0, GRID_LENGTH, height / 2)
    glScalef(GRID_LENGTH * 2, wall_thickness, height)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.0, 1.0, 0.0)
    glPushMatrix()
    glTranslatef(0, -GRID_LENGTH, height / 2)
    glScalef(GRID_LENGTH * 2, wall_thickness, height)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.5, 0.8, 0.8)
    glPushMatrix()
    glTranslatef(GRID_LENGTH, 0, height / 2)
    glScalef(wall_thickness, GRID_LENGTH * 2, height)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(1.0, 1.0, 1.0)
    glPushMatrix()
    glTranslatef(-GRID_LENGTH, 0, height / 2)
    glScalef(wall_thickness, GRID_LENGTH * 2, height)
    glutSolidCube(1)
    glPopMatrix()
    glPopMatrix()

def find_nearest_collectible():
    nearest = None
    min_dist = float('inf')

    #bonus collectibles
    for bonus in bonus_collectibles:
        if bonus[3]:
            dist = ((car_x - bonus[0])**2 + (car_y - bonus[1])**2)**0.5
            if dist < min_dist:
                min_dist = dist
                nearest = bonus

    #regular collectibles
    for col in collectibles:
        if col[3]:
            dist = ((car_x - col[0])**2 + (car_y - col[1])**2)**0.5
            if dist < min_dist:
                min_dist = dist
                nearest = col

    return nearest

def auto_drive_to_target():
    global car_speed, car_angle, cheat_target
    if not cheat_mode:
        return
    cheat_target = find_nearest_collectible()
    if cheat_target is None:
        return
    dx = cheat_target[0] - car_x
    dy = cheat_target[1] - car_y
    target_angle = math.degrees(math.atan2(dx, dy))
    angle_diff = target_angle - car_angle
    while angle_diff > 180:
        angle_diff -= 360
    while angle_diff < -180:
        angle_diff += 360
    turn_rate = 8
    if abs(angle_diff) > turn_rate:
        if angle_diff > 0:
            car_angle += turn_rate
        else:
            car_angle -= turn_rate
    else:
        car_angle = target_angle
    distance = (dx**2 + dy**2)**0.5
    if distance < 100:
        car_speed = min(car_max_speed * 0.5, distance / 20)
    elif abs(angle_diff) > 45:
        car_speed = car_max_speed * 0.7
    else:
        car_speed = car_max_speed * 1.5
def update_car():
    global car_x, car_y, car_speed, car_angle
    if game_state == "PLAYING":
        if cheat_mode:
            auto_drive_to_target()
        else:
            if car_speed > 0:
                car_speed = max(0, car_speed - car_deceleration * 0.1)
            elif car_speed < 0:
                car_speed = min(0, car_speed + car_deceleration * 0.1) 
            if key_states[b' ']:
                if car_speed > 0:
                    car_speed = max(0, car_speed - car_deceleration * 2)
                elif car_speed < 0:
                    car_speed = min(0, car_speed + car_deceleration * 2)
            if key_states[b'w'] or key_states[b'W']:
                car_speed = min(car_speed + car_acceleration, car_max_speed)
            if key_states[b's'] or key_states[b'S']:
                car_speed = max(car_speed - car_acceleration, -car_max_speed)
            if key_states[b'a'] or key_states[b'A']:
                turn_factor = max(0.5, min(1.5, abs(car_speed) / car_max_speed))
                car_angle += car_turn_speed * turn_factor
            if key_states[b'd'] or key_states[b'D']:
                turn_factor = max(0.5, min(1.5, abs(car_speed) / car_max_speed))
                car_angle -= car_turn_speed * turn_factor
        rad = math.radians(car_angle)
        car_x += car_speed * math.sin(rad)
        car_y += car_speed * math.cos(rad)
        if car_x > GRID_LENGTH:
            car_x = GRID_LENGTH
            if car_speed > 0:
                car_speed *= -0.5 
        elif car_x < -GRID_LENGTH:
            car_x = -GRID_LENGTH
            if car_speed > 0:
                car_speed *= -0.5

        if car_y > GRID_LENGTH:
            car_y = GRID_LENGTH
            if car_speed > 0:
                car_speed *= -0.5
        elif car_y < -GRID_LENGTH:
            car_y = -GRID_LENGTH
            if car_speed > 0:
                car_speed *= -0.5

def check_collectibles():
    global score
    for col in collectibles:
        if col[3]:
            dist = ((car_x - col[0])**2 + (car_y - col[1])**2)**0.5
            if dist < 50:
                col[3] = False
                score += 10
    for bonus in bonus_collectibles:
        if bonus[3]:
            dist = ((car_x - bonus[0])**2 + (car_y - bonus[1])**2)**0.5
            if dist < 50:
                bonus[3] = False
                score += 50
def check_obstacles():
    global lives, score, car_speed    
    for obs in obstacles:
        if obs[3]:
            dist = ((car_x - obs[0])**2 + (car_y - obs[1])**2)**0.5
            if dist < 60:
                obs[3] = False
                lives -= 1
                score = max(0, score - 20)
                # Car bounces back when hitting obstacle
                car_speed *= -0.8
                return True
    return False

def check_game_over():
    global game_state
    if game_state == "PLAYING":
        elapsed = time.time() - start_time
        if elapsed >= timer:
            game_state = "LOSE"
        if lives <= 0:
            game_state = "LOSE"
        all_collected = True
        for col in collectibles:
            if col[3]:
                all_collected = False
                break
        for bonus in bonus_collectibles:
            if bonus[3]:
                all_collected = False
                break
        if all_collected:
            game_state = "WIN"

def reset_game():
    global score, lives, start_time, game_state, cheat_mode, timer
    global car_x, car_y, car_angle, car_speed, car_max_speed, cheat_target
    score = 0
    lives = 3
    cheat_mode = False
    cheat_target = None
    car_x = 0
    car_y = 0
    car_angle = 0
    car_speed = 0
    timer = difficulty_settings[difficulty]["timer"]
    car_max_speed = difficulty_settings[difficulty]["speed"]
    init_collectibles()
    game_state = "PLAYING"
    start_time = time.time()
def keyboardListener(key, x, y):
    global game_state, car_color_index, difficulty, cheat_mode
    global car_speed, car_angle, car_max_speed, camera_mode
    #  key states for movement
    if key in key_states:
        key_states[key] = True
    if game_state == "MENU":
        if key == b'p' or key == b'P':
            reset_game()
        elif key == b'c' or key == b'C':
            car_color_index = (car_color_index + 1) % len(car_colors)
        elif key == b'1':
            difficulty = "EASY"
        elif key == b'2':
            difficulty = "MEDIUM"
        elif key == b'3':
            difficulty = "HARD"
    elif game_state == "PLAYING":
        # J, K, L for camera control
        if key == b'j' or key == b'J':
            camera_mode = "FIRST"
        elif key == b'k' or key == b'K':
            camera_mode = "THIRD"
        elif key == b'l' or key == b'L':
            camera_mode = "TOP"

        if key == b'v' or key == b'V':
            cheat_mode = not cheat_mode
            if not cheat_mode:
                car_speed = 0

    elif game_state in ["WIN", "LOSE"]:
        if key == b'r' or key == b'R':
            reset_game()
        elif key == b'm' or key == b'M':
            game_state = "MENU"

    glutPostRedisplay()

def keyboardUpListener(key, x, y):
    if key in key_states:
        key_states[key] = False
def specialKeyListener(key, x, y):
    pass
def mouseListener(button, state, x, y):
    pass
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    if game_state == "PLAYING":
        rad = math.radians(car_angle)
        if camera_mode == "FIRST":
            # First person view
            eye_x = car_x + 10 * math.sin(rad)
            eye_y = car_y + 10 * math.cos(rad)
            eye_z = car_z + 25  # Eye level inside car
            look_x = car_x + 200 * math.sin(rad)
            look_y = car_y + 200 * math.cos(rad)
            look_z = car_z + 10 

            gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 0, 1)

        elif camera_mode == "THIRD":
            # Third person view
            eye_x = car_x - 150 * math.sin(rad)
            eye_y = car_y - 150 * math.cos(rad)
            eye_z = car_z + 100 

            # Look at the car
            look_x = car_x + 20 * math.sin(rad)
            look_y = car_y + 20 * math.cos(rad)
            look_z = car_z + 20

            gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 0, 1)

        elif camera_mode == "TOP":
            # Top view
            gluLookAt(car_x, car_y, 800, car_x, car_y, 0, 0, 1, 0)

    else:
        gluLookAt(0, -500, 500, 0, 0, 0, 0, 0, 1)

def draw_windshield_frame():
    if game_state != "PLAYING" or camera_mode != "FIRST":
        return
    #interior frame
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    #dashboard 
    glColor3f(0.1, 0.1, 0.1)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(1000, 0)
    glVertex2f(1000, 150)
    glVertex2f(0, 150)
    glEnd()
    #left pillar
    glBegin(GL_QUADS)
    glVertex2f(0, 150)
    glVertex2f(150, 150)
    glVertex2f(150, 800)
    glVertex2f(0, 800)
    glEnd()
    # right pillar
    glBegin(GL_QUADS)
    glVertex2f(850, 150)
    glVertex2f(1000, 150)
    glVertex2f(1000, 800)
    glVertex2f(850, 800)
    glEnd()
    #roof 
    glBegin(GL_QUADS)
    glVertex2f(0, 650)
    glVertex2f(1000, 650)
    glVertex2f(1000, 800)
    glVertex2f(0, 800)
    glEnd()
    # Windshield border
    glColor3f(0.3, 0.3, 0.3)
    glLineWidth(8)
    glBegin(GL_LINE_LOOP)
    glVertex2f(150, 150)
    glVertex2f(850, 150)
    glVertex2f(850, 650)
    glVertex2f(150, 650)
    glEnd()
    glLineWidth(1)
    #white text
    glColor3f(1, 1, 1)
    glRasterPos2f(420, 670)
    for ch in "WINDSHIELD VIEW":
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, ord(ch))

def draw_rear_mirror():
    if game_state != "PLAYING" or camera_mode == "TOP":
        return

    # Mirror viewport
    glViewport(720, 520, 250, 150)

    # Setup mirror camera
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, 250.0/150.0, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    rad = math.radians(car_angle)

    # for looking backward
    eye_x = car_x - 200 * math.sin(rad)
    eye_y = car_y - 200 * math.cos(rad)
    eye_z = car_z + 80

    look_x = car_x - 400 * math.sin(rad)
    look_y = car_y - 400 * math.cos(rad)
    look_z = car_z

    gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 0, 1)

    # scene in mirror
    draw_grid()
    draw_car()
    draw_collectibles()
    draw_obstacles() 

    # mirror frame
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    glColor3f(0.2, 0.2, 0.2)
    glLineWidth(5)
    glBegin(GL_LINE_LOOP)
    glVertex2f(720, 520)
    glVertex2f(970, 520)
    glVertex2f(970, 670)
    glVertex2f(720, 670)
    glEnd()
    glLineWidth(1)

    # label white text
    glColor3f(1, 1, 1)
    glRasterPos2f(800, 680)
    for ch in "REAR VIEW":
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_10, ord(ch))

def animate(value):
    if game_state == "PLAYING":
        update_car()
        check_collectibles()
        check_obstacles()  # obstacle collisions
        check_game_over()

    glutPostRedisplay()
    glutTimerFunc(16, animate, 0)

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    # Main view
    glViewport(0, 0, 1000, 800)
    setupCamera()

    if game_state == "MENU":
        draw_grid()
        draw_menu()
    elif game_state == "PLAYING":
        draw_grid()
        if camera_mode != "FIRST":
            draw_car()

        draw_collectibles()
        draw_obstacles() 

        #  rear view mirror
        draw_rear_mirror()

        #windshield frame in first person
        draw_windshield_frame()

        #main viewport for HUD
        glViewport(0, 0, 1000, 800)
        draw_hud()

    elif game_state == "WIN":
        draw_grid()
        draw_win_screen()
    elif game_state == "LOSE":
        draw_grid()
        draw_lose_screen()

    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"3D Car Game - Multiple Camera Views")

    glEnable(GL_DEPTH_TEST)
    glClearColor(0.1, 0.1, 0.15, 1.0)

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutKeyboardUpFunc(keyboardUpListener) 
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutTimerFunc(0, animate, 0)

    glutMainLoop()

if __name__ == "__main__":
    main()
