import pygame
from constants import *
from animation import Animator

# Constant definitions
BASETILEWIDTH = 8
BASETILEHEIGHT = 8
DEATH = 5

# Definition of the spritesheet class, which allows sprites to be loaded and used conveniently
class Spritesheet:
    # Init method
    def __init__(self):
        self.sheet = pygame.image.load("spritesheet.png").convert()
        transcolor = self.sheet.get_at((0,0))
        self.sheet.set_colorkey(transcolor)
        width = int(self.sheet.get_width() / BASETILEWIDTH * TILEWIDTH)
        height = int(self.sheet.get_height() / BASETILEHEIGHT * TILEHEIGHT)
        self.sheet = pygame.transform.scale(self.sheet, (width, height))

    # Get image method: takes coordinates and width and height of the requested graphic
    def getImage(self, x, y, width, height):
        x *= TILEWIDTH
        y *= TILEHEIGHT
        self.sheet.set_clip(pygame.Rect(x, y, width, height))
        return self.sheet.subsurface(self.sheet.get_clip())

# Definition of the Pac-Man sprites subclass, which specifically handles Pac-Man's sprites
class PacManSprites(Spritesheet):
    # Init method: takes an entity
    def __init__(self, entity):
        Spritesheet.__init__(self)
        self.entity = entity
        self.entity.image = self.getStartImage()
        self.animations = {}
        self.defineAnimations()
        self.stopimage = (8, 0)

    # Get start image method
    def getStartImage(self):
        return self.getImage(8, 0)
    
    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)
    
    # Define animations method
    def defineAnimations(self):
        self.animations[LEFT] = Animator(((8, 0), (0, 0), (0, 2), (0, 0)), 30)
        self.animations[RIGHT] = Animator(((8, 0), (2, 0), (2, 2), (2, 0)), 30)
        self.animations[UP] = Animator(((8, 0), (6, 0), (6, 2), (6, 0)), 30)
        self.animations[DOWN] = Animator(((8, 0), (4, 0), (4, 2), (4, 0)), 30)
        self.animations[DEATH] = Animator(((4, 14), (6, 14), (8, 14), (10, 14), (12, 14), (14, 14), (16, 14), (18, 14), (20, 14), (22, 14), (24, 14), (24, 14), (4, 12)), 8, False)

    # Update method: handles all sprite changes based on change in time
    def update(self, dt):
        if self.entity.alive == True:
            if self.entity.direction == LEFT:
                self.entity.image = self.getImage(*self.animations[LEFT].update(dt))
            elif self.entity.direction == RIGHT:
                self.entity.image = self.getImage(*self.animations[RIGHT].update(dt))
            elif self.entity.direction == UP:
                self.entity.image = self.getImage(*self.animations[UP].update(dt))
            elif self.entity.direction == DOWN:
                self.entity.image = self.getImage(*self.animations[DOWN].update(dt))
            elif self.entity.direction == STOP:
                self.entity.image = self.getImage(*self.stopimage)
        else:
            self.entity.image = self.getImage(*self.animations[DEATH].update(dt))

    # Reset method
    def reset(self):
        for key in list(self.animations.keys()):
            self.animations[key].reset()
    
# Definition of the ghost sprites subclass, which specifically handles the ghosts' sprites
class GhostSprites(Spritesheet):
    # Init method: takes an entity
    def __init__(self, entity):
        Spritesheet.__init__(self)
        self.y = {BLINKY:4, PINKY:6, INKY:8, CLYDE:10}
        self.entity = entity
        self.entity.image = self.getStartImage()
        self.animations = {}
        self.defineAnimations()

    # Get start image method
    def getStartImage(self):
        if self.entity.name == BLINKY:
            return self.getImage(0, self.y[self.entity.name])
        elif self.entity.name == PINKY:
            return self.getImage(8, self.y[self.entity.name])
        else:
            return self.getImage(12, self.y[self.entity.name])
    
    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)
    
    # Define animations method
    def defineAnimations(self):
        y = self.y[self.entity.name]
        self.animations[LEFT] = Animator(((0, y), (2, y)), 6)
        self.animations[RIGHT] = Animator(((4, y), (6, y)), 6)
        self.animations[UP] = Animator(((12, y), (14, y)), 6)
        self.animations[DOWN] = Animator(((8, y), (10, y)), 6)
        self.animations[3] = Animator(((0, 12), (2, 12)), 6)
        self.animations[4] = Animator(((0, 14), (2, 14)), 6)

    # Update method: handles all sprite changes
    def update(self, dt):
        if self.entity.mode.current in [SCATTER, CHASE]:
            if self.entity.direction == LEFT:
                self.entity.image = self.getImage(*self.animations[LEFT].update(dt))
            elif self.entity.direction == RIGHT:
                self.entity.image = self.getImage(*self.animations[RIGHT].update(dt))
            elif self.entity.direction == DOWN:
                self.entity.image = self.getImage(*self.animations[DOWN].update(dt))
            elif self.entity.direction == UP:
                self.entity.image = self.getImage(*self.animations[UP].update(dt))
        elif self.entity.mode.current == FRIGHTENED:
            if self.entity.mode.time - self.entity.mode.timer < 2 and self.entity.mode.timer%0.5 < 0.25:
                self.entity.image = self.getImage(*self.animations[4].update(dt))
            else:
                self.entity.image = self.getImage(*self.animations[3].update(dt))
        elif self.entity.mode.current == SPAWN:
            if self.entity.direction == LEFT:
                self.entity.image = self.getImage(8, 12)
            elif self.entity.direction == RIGHT:
                self.entity.image = self.getImage(10, 12)
            elif self.entity.direction == DOWN:
                self.entity.image = self.getImage(12, 12)
            elif self.entity.direction == UP:
                self.entity.image = self.getImage(14, 12)

# Definition of the fruit sprites subclass, which specifically handles fruit sprites
class FruitSprites(Spritesheet):
    # Init method: takes an entity and level number
    def __init__(self, entity, level):
        Spritesheet.__init__(self)
        self.entity = entity
        self.entity.image = self.getStartImage(level)

    # Get start image method: takes a level number
    def getStartImage(self, level):
        if level > len(FRUITTABLE) - 1:
            return self.getImage(FRUITTABLE[len(FRUITTABLE) - 1][0][0], FRUITTABLE[len(FRUITTABLE) - 1][0][1])
        return self.getImage(FRUITTABLE[level][0][0], FRUITTABLE[level][0][1])
    
    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)

# Definition of the life sprites subclass, used for the life icons in the bottom-left corner of the screen
class LifeSprites(Spritesheet):
    # Init method: takes the number of lives
    def __init__(self, numlives):
        Spritesheet.__init__(self)
        self.resetLives(numlives)

    # Remove image method: used for when a life is lost
    def removeImage(self):
        if len(self.images) > 0:
            self.images.pop(0)
    
    # Reset lives method: resets the life display
    def resetLives(self, numlives):
        self.images = []
        for i in range(numlives):
            self.images.append(self.getImage(8, 2))
    
    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)

# Definition of the maze sprites subclass, used to handle maze tiles
class MazeSprites(Spritesheet):
    # Init method: takes the tile and rotation strings that define a maze
    def __init__(self, maze, rot):
        Spritesheet.__init__(self)
        self.data = self.readMaze(maze)
        self.rotdata = self.readMaze(rot)

    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, TILEWIDTH, TILEHEIGHT)
    
    # Read maze method
    def readMaze(self, maze):
        return [elements.split() for elements in maze.strip().split("\n")]
    
    # Construct background method: builds the background from the maze tiles
    def constructBackground(self, background, y):
        for row in list(range(len(self.data))):
            for col in list(range(len(self.data[0]))):
                if self.data[row][col].isdigit() or self.data[row][col] in ['A', 'B']:
                    x = int(self.data[row][col], 16) + 16
                    sprite = self.getImage(x, y)
                    rotval = int(self.rotdata[row][col])
                    sprite = self.rotate(sprite, rotval)
                    background.blit(sprite, (col*TILEWIDTH, row*TILEHEIGHT))
                elif self.data[row][col] == '=':
                    sprite = self.getImage(27, 12)
                    background.blit(sprite, (col*TILEWIDTH, row*TILEHEIGHT))
        return background
    
    # Rotate method: handles rotating the tiles
    def rotate(self, sprite, value):
        return pygame.transform.rotate(sprite, value*90)

# Definition of the dot sprites subclass, which specifically handles dot sprites
class DotSprites(Spritesheet):
    # Init method
    def __init__(self, dot):
        Spritesheet.__init__(self)
        self.dot = dot
        self.dot.image = self.getStartImage()

    # Get start image method
    def getStartImage(self):
        return self.getImage(27, 13)
    
    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, TILEWIDTH, TILEHEIGHT)

# Definition of the fruit counter sprites subclass, used for the fruit counter in the bottom-right
class FruitCounterSprites(Spritesheet):
    # Init method
    def __init__(self, level):
        Spritesheet.__init__(self)
        self.resetFruits(level)

    # Remove image method
    def removeImage(self):
        if len(self.images) > 0:
            self.images.pop(0)

    # Reset fruits method: updates the counter based on the level
    def resetFruits(self, level):
        self.images = []
        for i in range(level + 1):
            if i > len(FRUITTABLE) - 1:
                self.images.append(self.getImage(FRUITTABLE[len(FRUITTABLE) - 1][0][0], FRUITTABLE[len(FRUITTABLE) - 1][0][1]))
            else:
                self.images.append(self.getImage(FRUITTABLE[i][0][0], FRUITTABLE[i][0][1]))
            if len(self.images) > 7:
                self.removeImage()

    # Get image method
    def getImage(self, x, y):
        return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)
    
# Definition of the point sprites subclass, used for point graphics that appear during gameplay
class PointSprites(Spritesheet):
    # Init method: takes an entity and point value
    def __init__(self, entity, pts):
        Spritesheet.__init__(self)
        self.entity = entity
        self.entity.image = self.getStartImage(pts)

    # Get start image method
    def getStartImage(self, pts):
        if pts == 100:
            return self.getImage(10, 0, 1)
        elif pts == 300:
            return self.getImage(10, 1, 1)
        elif pts == 400:
            return self.getImage(18, 12, 0)
        elif pts == 500:
            return self.getImage(10, 2, 1)
        elif pts == 700:
            return self.getImage(10, 3, 1)
        elif pts == 800:
            return self.getImage(20, 12, 0)
        elif pts == 1000:
            return self.getImage(12, 0, 2)
        elif pts == 1600:
            return self.getImage(22, 12, 0)
        elif pts == 2000:
            return self.getImage(12, 1, 2)
        elif pts == 3000:
            return self.getImage(12, 2, 2)
        elif pts == 5000:
            return self.getImage(12, 3, 2)
        else:
            return self.getImage(16, 12, 0)

    # Get image method: takes coordinates and an optional integer type
    def getImage(self, x, y, type=0):
        if type == 0: # Ghost points
            return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, 2*TILEHEIGHT)
        elif type == 1: # Fruit points (2 tiles)
            return Spritesheet.getImage(self, x, y, 2*TILEWIDTH, TILEHEIGHT)
        else: # Fruit points (4 tiles)
            return Spritesheet.getImage(self, x, y, 4*TILEWIDTH, TILEHEIGHT)