from tkinter import EW

import pygame, sys, time, random, json, argparse
lazy import snake_ai_agent
pygame.init()
pygame.joystick.init()
parser = argparse.ArgumentParser()
parser.add_argument("--reset", action="store_true")
parser.add_argument("--ghost", action="store_true")
parser.add_argument("--size", required=False, default=10)
parser.add_argument("--speed", required=False, default=5) # if you set it to 5 it will do nothing
args = parser.parse_args()

run_by_ai = False
screen_size = None
screen = None
name = None
icon = None
clock = None
text = None
text_small = None
checkerboard = None
snake = []
apple = (10, -10)
start_direction = (0,1)
started = False
current_direction = (1,0)
lenght = 3
elapsed_time = 0
speed = int(args.speed)
max_speed = 7.81
next_direction = []
high_scores = []
highscore_index = 0
reset = args.reset
ghost = args.ghost if args.size == 10 else True
new_highscore = False
hue = 0
rainbow = pygame.Color(0,0,0)
joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
training = True

FPS = 60
FRAME_TIME = 1000/speed
GREEN = pygame.Color("#36be36")
DARK_GREEN = pygame.Color("#279127")
RED = pygame.Color.from_normalized((1, 0, 0))
WHITE = pygame.Color.from_normalized((1, 1, 1))
DARK_GRAY = pygame.Color.from_normalized((0.1, 0.1, 0.1))
BLACK = pygame.Color.from_normalized((0, 0, 0))
BLOCK_SIZE = int(args.size)
BORDER = 100
EDGE_WIDTH = 3
BLOCK_WIDTH = int((screen.get_width() - 2 * BORDER)/BLOCK_SIZE)
BLOCK_HEIGHT = int((screen.get_height() - 2 * BORDER)/BLOCK_SIZE)
BUTTON_HEIGHT = BLOCK_HEIGHT * BLOCK_SIZE / 5
BUTTON_OFFSET = [-10,-5,0,5,10]
BUTTON_COLORS = [(1,1,1),(0,1,0),(0,0,1),(1,0,0),0]
BASE_SPEEDS = [5.00, 6.25, 7.81, 9.77, 12.21, 15.26, 19.07]
SPEED_BUTTONS = [pygame.Rect(BORDER, 0 * BUTTON_HEIGHT + BORDER + BUTTON_OFFSET[0], BLOCK_WIDTH * BLOCK_SIZE, BUTTON_HEIGHT),
                 pygame.Rect(BORDER, 1 * BUTTON_HEIGHT + BORDER + BUTTON_OFFSET[1], BLOCK_WIDTH * BLOCK_SIZE, BUTTON_HEIGHT),
                 pygame.Rect(BORDER, 2 * BUTTON_HEIGHT + BORDER + BUTTON_OFFSET[2], BLOCK_WIDTH * BLOCK_SIZE, BUTTON_HEIGHT),
                 pygame.Rect(BORDER, 3 * BUTTON_HEIGHT + BORDER + BUTTON_OFFSET[3], BLOCK_WIDTH * BLOCK_SIZE, BUTTON_HEIGHT),
                 pygame.Rect(BORDER, 4 * BUTTON_HEIGHT + BORDER + BUTTON_OFFSET[4], BLOCK_WIDTH * BLOCK_SIZE, BUTTON_HEIGHT),]



def CheckMovement(current_direction, direction_buffer):
    if run_by_ai:
        direction = snake_ai_agent.GetMove()
        opposite = (-current_direction[0], -current_direction[1])
        if direction != opposite:
            current_direction = direction
        if Move(current_direction):
            return (1, 0)
        return current_direction
    else:
        if direction_buffer:
            current_direction = direction_buffer.pop(0)
        if Move(current_direction):
            return (1, 0)
    return current_direction

def UpdateRainbow(speed = 1):
    global hue, rainbow
    hue += speed
    if hue > 360:
        hue -= 360
    rainbow.hsva = (hue, 100, 100, 100)

def Move(direction):
    head_x, head_y= snake[0]
    dx, dy = direction
    new_head = (head_x + dx, head_y + dy)
    if new_head != apple:
        snake.pop()
    if new_head in snake:
        Reset()
        return True
    elif new_head[0] < 0 or new_head[1] > 0 or new_head[0] > BLOCK_WIDTH -1 or new_head[1] < -BLOCK_HEIGHT + 1:
        Reset()
        return True
    else:
        global lenght, new_highscore, speed, FRAME_TIME
        if new_head == apple:
            lenght += 1
            NewApple()
        snake.insert(0, new_head)
        if lenght== BLOCK_WIDTH * BLOCK_HEIGHT:
            Win()
        if args.speed == 5:
            speed = min(speed * 1.1, max_speed)
        FRAME_TIME = 1000/speed
        new_highscore = True if lenght-3 > high_scores[highscore_index] else False
        high_scores[highscore_index] = max(high_scores[highscore_index], lenght - 3)
    return False

def NewApple():
    while True:
        x = random.randint(0,BLOCK_WIDTH - 1)
        y = random.randint(0,abs(BLOCK_HEIGHT - 1))
        global apple, lenght, highscore_index
        candidate = (x,-y)
        if candidate not in snake:
            apple = candidate
            return

def GameLoop():
    global elapsed_time, current_direction
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                Save()
                pygame.quit()
                sys.exit(0)
            if not run_by_ai:
                if event.type == pygame.KEYDOWN:
                    key_directions = {
                        pygame.K_w: (0, 1),
                        pygame.K_d: (1, 0),
                        pygame.K_s: (0, -1),
                        pygame.K_a: (-1, 0),
                    }
                    requested = key_directions.get(event.key)
                    if requested is not None and len(next_direction) < 2:
                        previous = next_direction[-1] if next_direction else current_direction
                        opposite = (-previous[0], -previous[1])
                        if requested != previous and requested != opposite:
                            next_direction.append(requested)
                if event.type == pygame.JOYAXISMOTION and joystick is not None:
                    x = joystick.get_axis(0)
                    y = joystick.get_axis(1)
                    dead_zone = 0.5
                    requested = None
                    if abs(x) > dead_zone or abs(y) > dead_zone:
                        if abs(x) > abs(y):
                            requested = (1, 0) if x > 0 else (-1, 0)
                        else:
                            requested = (0, -1) if y > 0 else (0, 1)
                    if requested is not None and len(next_direction) < 2:
                        previous = next_direction[-1] if next_direction else current_direction
                        opposite = (-previous[0], -previous[1])
                        if requested != previous and requested != opposite:
                            next_direction.append(requested)
                if event.type == pygame.JOYHATMOTION and joystick is not None:
                    x, y = event.value
                    requested = None
                    if y != 0:
                        requested = (0, y)
                    elif x != 0:
                        requested = (x,0)
                    if requested is not None and len(next_direction) < 2:
                        previous = next_direction[-1] if next_direction else current_direction
                        opposite = (-previous[0], -previous[1])
                        if requested != previous and requested != opposite:
                            next_direction.append(requested)
        elapsed_time += min(clock.get_time(), 100)
        if elapsed_time >= FRAME_TIME:
            current_direction = CheckMovement(current_direction, next_direction)
            elapsed_time -= FRAME_TIME
        screen.fill((0,0,0))
        screen.blit(checkerboard,(0,0))
        DrawScore()
        UpdateRainbow()
        for i in snake:
            segment = pygame.Rect(BORDER + (i[0] * BLOCK_SIZE), BORDER + (-i[1] * BLOCK_SIZE), BLOCK_SIZE, BLOCK_SIZE)
            pygame.draw.rect(screen, GREEN if snake.index(i) % 2 == 0 else DARK_GREEN, segment)
        pygame.draw.rect(screen, RED, pygame.Rect(BORDER + (apple[0] * BLOCK_SIZE), BORDER - (apple[1] * BLOCK_SIZE), BLOCK_SIZE, BLOCK_SIZE))
        pygame.draw.rect(screen, WHITE, (BORDER-EDGE_WIDTH, 
                                         BORDER-EDGE_WIDTH, 
                                         (screen.width - 2 * BORDER) + (2 * EDGE_WIDTH), 
                                         (screen.height - 2 * BORDER) + (2 * EDGE_WIDTH)),
                                         EDGE_WIDTH)
        pygame.display.flip()
        clock.tick(FPS)

def Reset():
    global speed, FRAME_TIME, current_direction, lenght, highscore_index, lenght, high_scores, new_highscore, max_speed, elapsed_time
    Save()
    NewApple()
    snake.clear()
    next_direction.clear()
    for _ in range(3):
        segment = (BLOCK_WIDTH/2, -BLOCK_HEIGHT/2)
        snake.append(segment)
    if not run_by_ai:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for button in SPEED_BUTTONS:
                        if button.collidepoint(event.pos):
                            if args.speed == 5:
                                speed = BASE_SPEEDS[SPEED_BUTTONS.index(button)]
                            else:
                                speed = int(args.speed)
                            max_speed = BASE_SPEEDS[SPEED_BUTTONS.index(button)+2]
                            FRAME_TIME = 1000/speed
                            current_direction = (1,0)
                            lenght = 3
                            highscore_index = SPEED_BUTTONS.index(button)
                            new_highscore = False
                            elapsed_time = 0
                            GameLoop()
            screen.fill(BLACK)
            for button in SPEED_BUTTONS:
                color = pygame.Color.from_normalized(BUTTON_COLORS[SPEED_BUTTONS.index(button)]) if SPEED_BUTTONS.index(button) < 4 else rainbow
                pygame.draw.rect(screen, color, button, 3, border_radius=10)
                buttonsurface = text_small.render(f"Speed: {SPEED_BUTTONS.index(button)+1} Highscore: {high_scores[SPEED_BUTTONS.index(button)]}", False, WHITE)
                buttonrect = buttonsurface.get_rect()
                buttonrect.center = button.center
                screen.blit(buttonsurface, buttonrect)
            UpdateRainbow(5)
            pygame.display.flip()
            clock.tick(FPS)
    else:
        speed = 5
        max_speed = 7.81
        FRAME_TIME = 1000/speed
        current_direction = (1,0)
        lenght = 3
        highscore_index = 0
        new_highscore = False
        elapsed_time = 0
        GameLoop()

def init():
    global screen, clock, text, text_small, checkerboard
    screen_size = (640,480)
    screen = pygame.display.set_mode(screen_size)
    name = "Snake Game!!"
    icon = pygame.transform.scale(pygame.image.load("animals_12170977.png"), (32,32))
    clock = pygame.time.Clock()
    text = pygame.font.Font("PressStart2P-Regular.ttf", 30)
    text_small = pygame.font.Font("PressStart2P-Regular.ttf", 15)
    checkerboard = pygame.surface.Surface((screen_size))
    pygame.display.set_caption(name)
    pygame.display.set_icon(icon)
    return

def Win():
    screen.fill(BLACK)
    winscreen = text.render("You Won!", False, RED)
    winrect = winscreen.get_rect()
    screenrect = screen.get_rect()
    winrect.center = screenrect.center
    screen.blit(winscreen, winrect)
    pygame.display.flip()
    time.sleep(2)
    pygame.quit()
    sys.exit()


def DrawCheckerboard():
    for row in range(BLOCK_WIDTH):
        for column in range(abs(BLOCK_HEIGHT)):
            if (row+column) % 2 == 0:
                color = DARK_GRAY
            else:
                color = BLACK
            x = row * BLOCK_SIZE + BORDER
            y = column * BLOCK_SIZE + BORDER
            pygame.draw.rect(checkerboard, color , (x, y, BLOCK_SIZE, BLOCK_SIZE))

def Load():
    global reset, run_by_ai, high_scores
    if not run_by_ai:
        init()
        if not reset:
            try:
                with open("saves.json") as file:
                    save_file = json.load(file)
                    high_scores.clear()
                    for x in save_file:
                        high_scores.append(x)
            except:
                high_scores = [0,0,0,0,0]
        else:
            high_scores = [0,0,0,0,0]
        Reset()
    else:
        if not reset:
            try:
                with open("saves_ai.json") as file:
                    save_file = json.load(file)
                    high_scores.clear()
                    for x in save_file:
                        high_scores.append(x)
            except:
                high_scores = [0,0,0,0,0]
        else:
            high_scores = [0,0,0,0,0]
        snake.clear()
        next_direction.clear()
        for x in range(3):
            segment = (BLOCK_WIDTH/2-x, -BLOCK_HEIGHT/2-x)
            snake.append(segment)
        GameLoop()

def Save():
    if ghost:
        return
    if not run_by_ai:
        with open("saves.json","w") as save_file:
            json.dump(high_scores, save_file,indent=4)
            return
    else:
        with open("saves_ai.json","w") as save_file:
            json.dump(high_scores, save_file,indent=4)
            return
    
def DrawScore():
    scoresurface = text_small.render(f"Score: {lenght - 3} Highscore: {high_scores[highscore_index]}", False, WHITE if not new_highscore else rainbow)
    scorerect = scoresurface.get_rect()
    scorerect.topleft = (10,10)
    screen.blit(scoresurface, scorerect)
    
def TrainAi():
    def reset():
            global lenght, current_direction
            lenght = 3
            snake.clear
            for x in range(3):
                segment = (BLOCK_WIDTH/2-x, -BLOCK_HEIGHT/2-x)
                snake.append(segment)
            current_direction = (1,0)
    reset()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        hx, hy = snake[-1]
        move = snake_ai_agent.GetMove()
        hx = move[0];hy = move[1]
        snake.append((hx,hy))
        
if __name__ == "__main__":
    TrainAi()
    DrawCheckerboard()
    Load()