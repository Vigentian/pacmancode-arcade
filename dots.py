import pygame
from vector import Vector2
from constants import *
from sprites import DotSprites

# Definition of the Dot class for dots that Pac-Man can eat
class Dot:
    # Init method: takes the coordinates of a tile on the screen
    def __init__(self, row, column):
        self.name = DOT
        self.position = Vector2(column*TILEWIDTH, row*TILEHEIGHT)
        self.color = TAN
        self.radius = int(1 * TILEWIDTH/8)
        self.collideRadius = int(1 * TILEWIDTH/8)
        self.points = 10
        self.visible = True
        self.sprites = DotSprites(self)
    
    # Render method: render the dot to the screen
    def render(self, screen):
        if self.visible:
            if self.image is not None:
                p = self.position
                screen.blit(self.image, p.asTuple())
            else: # Failsafe for if there is no image using pygame's built-in circle drawing function
                pygame.draw.circle(screen, self.color, p.asInt(), self.radius)

# Definition of the Power Pellet subclass of Dot
class PowerPellet(Dot):
    # Init method: takes the coordinates of a tile on the screen
    def __init__(self, row, column):
        Dot.__init__(self, row, column)
        self.name = POWERPELLET
        self.radius = int(4 * TILEWIDTH/8)
        self.points = 50
        self.flashTime = 1/6
        self.timer = 0
        self.image = self.sprites.getImage(27, 14)

    # Update method: responsible for flashing the power pellet
    def update(self, dt):
        self.timer += dt
        if self.timer >= self.flashTime:
            self.visible = not self.visible
            self.timer = 0

# Definition of the dot group class, a convenient container for dots
class DotGroup:
    # Init method: takes a maze and creates dots from it
    def __init__(self, maze):
        self.dotList = []
        self.powerpellets = []
        self.createDotList(maze)
        self.numEaten = 0

    # Update method: responsible for flashing the power pellets
    def update(self, dt):
        for powerpellet in self.powerpellets:
            powerpellet.update(dt)

    # Create dot list method: create a list of dots from given maze data
    def createDotList(self, maze):
        data = self.readDots(maze)
        for row in range(len(data)):
            for col in range(len(data[0])):
                if data[row][col] in ['.', '+']:
                    self.dotList.append(Dot(row, col))
                elif data[row][col] in ['P', 'p']:
                    pp = PowerPellet(row, col)
                    self.dotList.append(pp)
                    self.powerpellets.append(pp)

    # Read dots method: utility method to get elements from the maze data
    def readDots(self, maze):
        return [elements.split() for elements in maze.strip().split("\n")]
    
    # Is empty method: convenient method to check if there are no dots (for ending the level)
    def isEmpty(self):
        if len(self.dotList) == 0:
            return True
        return False
    
    # Render method: handles rendering all dots in the group
    def render(self, screen):
        for dot in self.dotList:
            dot.render(screen)