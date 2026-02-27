
import pygame, sys, random, json, collections

pygame.init()

WIDTH, HEIGHT = 600, 400
BLOCK = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ultimate Snake Game 🐍")

clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22)

WHITE=(255,255,255); BLACK=(0,0,0); GREEN=(0,255,0)
RED=(255,0,0); BLUE=(50,153,213); GRAY=(120,120,120)

HIGHSCORE_FILE = "highscore.json"

def load_highscore():
    try:
        with open(HIGHSCORE_FILE) as f:
            return json.load(f)["highscore"]
    except:
        return 0

def save_highscore(score):
    with open(HIGHSCORE_FILE,"w") as f:
        json.dump({"highscore":score},f)

class Snake:
    def __init__(self):
        self.body=[[WIDTH//2, HEIGHT//2]]
        self.dir=(BLOCK,0)

    def move(self):
        head=self.body[-1]
        new=[head[0]+self.dir[0], head[1]+self.dir[1]]
        self.body.append(new)
        self.body.pop(0)

    def grow(self):
        self.body.insert(0,self.body[0])

    def draw(self):
        for b in self.body:
            pygame.draw.rect(screen,GREEN,(*b,BLOCK,BLOCK))

class Food:
    def __init__(self,walls):
        self.walls=walls
        self.spawn()

    def spawn(self):
        while True:
            self.x=random.randrange(0,WIDTH,BLOCK)
            self.y=random.randrange(0,HEIGHT,BLOCK)
            if [self.x,self.y] not in self.walls:
                break

    def draw(self):
        pygame.draw.rect(screen,RED,(self.x,self.y,BLOCK,BLOCK))

class Walls:
    def __init__(self):
        self.blocks=[]
        for i in range(0,WIDTH,BLOCK):
            self.blocks.append([i,0])
            self.blocks.append([i,HEIGHT-BLOCK])
        for i in range(0,HEIGHT,BLOCK):
            self.blocks.append([0,i])
            self.blocks.append([WIDTH-BLOCK,i])

    def draw(self):
        for b in self.blocks:
            pygame.draw.rect(screen,GRAY,(*b,BLOCK,BLOCK))

class AISnake(Snake):
    def bfs(self, food, walls):
        start=tuple(self.body[-1])
        target=(food.x, food.y)
        q=collections.deque([(start,[])])
        visited={start}
        moves=[(BLOCK,0),(-BLOCK,0),(0,BLOCK),(0,-BLOCK)]
        while q:
            (x,y),path=q.popleft()
            if (x,y)==target and path:
                return path[0]
            for dx,dy in moves:
                nx,ny=x+dx,y+dy
                if 0<=nx<WIDTH and 0<=ny<HEIGHT:
                    if (nx,ny) not in visited and [nx,ny] not in self.body and [nx,ny] not in walls:
                        visited.add((nx,ny))
                        q.append(((nx,ny),path+[(dx,dy)]))
        return self.dir

def menu():
    while True:
        screen.fill(BLUE)
        screen.blit(font.render("Ultimate Snake Game",True,WHITE),(180,100))
        screen.blit(font.render("1. Human Mode",True,WHITE),(220,150))
        screen.blit(font.render("2. AI Mode (BFS)",True,WHITE),(220,180))
        screen.blit(font.render("ESC to Quit",True,WHITE),(220,210))
        pygame.display.update()
        for e in pygame.event.get():
            if e.type==pygame.QUIT: sys.exit()
            if e.type==pygame.KEYDOWN:
                if e.key==pygame.K_1: return False
                if e.key==pygame.K_2: return True
                if e.key==pygame.K_ESCAPE: sys.exit()

def game(ai=False):
    snake=AISnake() if ai else Snake()
    walls=Walls()
    food=Food(walls.blocks)
    score=0; level=1; speed=10
    high=load_highscore()

    run=True
    while run:
        screen.fill(BLUE)
        for e in pygame.event.get():
            if e.type==pygame.QUIT: sys.exit()
            if not ai and e.type==pygame.KEYDOWN:
                if e.key==pygame.K_UP: snake.dir=(0,-BLOCK)
                if e.key==pygame.K_DOWN: snake.dir=(0,BLOCK)
                if e.key==pygame.K_LEFT: snake.dir=(-BLOCK,0)
                if e.key==pygame.K_RIGHT: snake.dir=(BLOCK,0)

        if ai:
            snake.dir=snake.bfs(food, walls.blocks)

        snake.move()

        if snake.body[-1]==[food.x,food.y]:
            food.spawn(); snake.grow(); score+=1
            if score%5==0: level+=1; speed+=2

        head=snake.body[-1]
        if head in walls.blocks or head in snake.body[:-1]:
            run=False

        snake.draw(); food.draw(); walls.draw()
        screen.blit(font.render(f"Score:{score} Level:{level} High:{high}",True,BLACK),(10,10))

        pygame.display.update()
        clock.tick(speed)

    if score>high: save_highscore(score)

while True:
    ai=menu()
    game(ai)
