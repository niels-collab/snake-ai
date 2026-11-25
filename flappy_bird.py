import argparse, sys, pygame, random, time

parser = argparse.ArgumentParser()
parser.add_argument("--size", type=int, default=40)
parser.add_argument("--speed", type=float, default=2.5)
parser.add_argument("--gravity", type=float, default=0.35)
parser.add_argument("--jmp_str", type=float, default=6.5)
parser.add_argument("--space", type=int, default=350)
args = parser.parse_args()

pygame.init()


class Bird(pygame.sprite.Sprite):
    def __init__(self, size, gravity, jmp_str):
        super().__init__()
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.image.fill((255,255,0,0))
        pygame.draw.aacircle(self.image, (255, 255, 0), (size / 2, size / 2), size / 2 - 1)

        self.rect = self.image.get_rect(center=(100,size/2))
        self.y = float(self.rect.y)
        self.velocity = 0.0
        self.gravity = gravity
        self.pressed = False
        self.jmp_str = jmp_str

    def update(self):
        keys = pygame.key.get_just_pressed()
        if keys[pygame.K_SPACE]:
            self.pressed = True
        if self.pressed:
            self.velocity = -self.jmp_str
            self.pressed = False
        
        self.velocity += self.gravity  # Positive Y pulls DOWN
        self.y += self.velocity
        self.rect.y = round(self.y)
        hitbox = self.rect.inflate(-8,-8)
        if hitbox.bottom >= 500 or player.rect.bottom < 0:
            Die()
        if hitbox.collidelist(pipes_rects) != -1:
            Die()


class Pipe(pygame.sprite.Sprite):
    def __init__(self, upper, pos, speed=2.5, gap=140):
        super().__init__()

        self.image = pygame.Surface((60, 450), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        pipes_rects.append(self.rect)
        if upper:
            self.rect.bottomleft = (screen.width,pos)
        else:
            self.rect.topleft = (screen.width,pos+gap)
        self.image.fill((10,120,10))
        self.x = screen.width + self.rect.width
        self.speed = speed
        self.scored = False
        self.upper = upper
        
    def update(self):
        self.x -= self.speed
        self.rect.right = round(self.x)
        if self.rect.right == 0:
            pipes_rects.pop(0)
            self.kill()
        if self.rect.right - player.rect.centerx < 2.5 and not self.scored and self.upper:
            self.scored = True
            global score, speed
            score+=1
            speed+=0.1

def Die():
    screen.fill((0,0,0))
    deathscreen = text.render(f"You died! Score: {score} \nPress SPACE to reset",False, (255,255,255))
    deathrect = deathscreen.get_rect()
    deathrect.center = (int(screen.width/2),int(screen.height/2))
    screen.blit(deathscreen,deathrect)
    pygame.display.flip()
    waiting = True
    time.sleep(1)
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
        clock.tick(60)
    Reset()

def AddPipe():
    pos = random.randint(edge,500-gap-edge)
    sprites.add(Pipe(True, pos, speed=speed, gap=gap), Pipe(False, pos, speed=speed, gap=gap))
    
def DrawScore():
    scoresurface = text_small.render(f"Score: {score}", False, (255,255,255))
    scorerect = scoresurface.get_rect()
    scorerect.topleft = (10,10)
    screen.blit(scoresurface, scorerect)

def Reset():
    global player, score, speed, pipe_distance, state

    sprites.empty()
    pipes_rects.clear()

    player = Bird(size=args.size, gravity=args.gravity,jmp_str=args.jmp_str)
    sprites.add(player)

    score = 0
    speed = args.speed
    pipe_distance = args.space
    state = "play"

    AddPipe()

text = pygame.font.Font("PressStart2P-Regular.ttf", 30)
text_small = pygame.font.Font("PressStart2P-Regular.ttf", 15)
score = 0
speed = args.speed
edge = 50
gap = 140
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()
player = Bird(size=args.size, gravity=args.gravity, jmp_str=args.jmp_str)
pipe_distance = args.space
sprites = pygame.sprite.Group(player)
pipes_rects = []
Reset()

screen.fill((135, 207, 235))
sprites.draw(screen)
DrawScore()
pygame.draw.rect(screen, (0,255,0), (0,500,screen.width,100))
startscreen = text.render('Press SPACE to start', False, (255,255,255))
startrect = startscreen.get_rect()
startrect.center = (int(screen.width/2),int(screen.height/2))
screen.blit(startscreen,startrect)
pygame.display.flip()
waiting = True
while waiting:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                waiting = False
            elif event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
    clock.tick(60)

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    if pipes_rects:
        if pipes_rects[-1].right < screen.width - pipe_distance:
            AddPipe()
    
    sprites.update()
    screen.fill((135, 207, 235))
    sprites.draw(screen)
    DrawScore()
    pygame.draw.rect(screen, (0,255,0), (0,500,screen.width,100))
    pygame.display.flip()
    clock.tick(60)