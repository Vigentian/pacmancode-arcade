import pygame
from pygame.locals import *
from vector import Vector2
from constants import *
from entity import Entity
from modes import ModeController
from sprites import GhostSprites

# Definition of the Ghost subclass of Entity, which the four main ghosts are derived from
class Ghost(Entity):
    # Init method: takes a node, Pac-Man object, Blinky object, and level number (the last three are optional)
    def __init__(self, node, pacman=None, blinky=None, level=0):
        Entity.__init__(self, node)
        self.name = GHOST
        self.points = 200
        self.goal = Vector2()
        # self.directionMethod = self.goalDirection
        self.pacman = pacman
        self.mode = ModeController(self, level)
        self.blinky = blinky
        self.homeNode = node

    # Reset method: resets the ghost's position, points, direction method, and mode
    def reset(self, level):
        Entity.reset(self)
        self.points = 200
        self.directionMethod = self.goalDirection
        self.mode.mainmode.timesModeChanged = 0
        self.mode.mainmode.scatter()
        self.normalMode(level)

    # Update method: responsible for updating the ghost's sprite, mode, and other attributes based on change in time
    def update(self, dt):
        self.sprites.update(dt)
        self.mode.update(dt)
        if self.mode.current is SCATTER:
            self.scatter()
        elif self.mode.current is CHASE:
            self.chase()
        Entity.update(self, dt)

    # Scatter method: defines the ghost's goal during scatter periods
    def scatter(self):
        self.goal = Vector2()

    # Chase method: defines the ghost's goal during chase periods
    def chase(self):
        self.goal = self.pacman.position

    # Start fright method: starts frightened mode for this ghost, takes an optional level argument
    def startFright(self, level=0):
        self.reverseDirection()
        self.mode.setFrightMode()
        if self.mode.current == FRIGHTENED:
            if level > len(GHOSTFRIGHTSPEEDTABLE) - 1:
                self.setSpeed(GHOSTFRIGHTSPEEDTABLE[len(GHOSTFRIGHTSPEEDTABLE) - 1]*TICKRATE)
            else:
                self.setSpeed(GHOSTFRIGHTSPEEDTABLE[level]*TICKRATE)
            self.directionMethod = self.randomDirection

    # Normal mode method: starts normal modes (scatter, chase) for this ghost, takes an optional level argument
    def normalMode(self, level=0):
        if level > len(GHOSTSPEEDTABLE) - 1:
            self.setSpeed(GHOSTSPEEDTABLE[len(GHOSTSPEEDTABLE) - 1]*TICKRATE)
        else:
            self.setSpeed(GHOSTSPEEDTABLE[level]*TICKRATE)
        self.directionMethod = self.goalDirection
        self.homeNode.denyAccess(DOWN, self)

    # Spawn method: defines the ghost's goal after it is eaten by Pac-Man
    def spawn(self):
        self.goal = self.spawnNode.position

    # Set spawn node method: sets the ghost's spawn node to the node provided as an argument
    def setSpawnNode(self, node):
        self.spawnNode = node

    # Start spawn method: sets the ghost to spawn mode
    def startSpawn(self):
        self.mode.setSpawnMode()
        if self.mode.current == SPAWN:
            self.setSpeed(100)
            self.directionMethod = self.goalDirection
            self.spawn()

# Definition of the Blinky subclass of Ghost
class Blinky(Ghost):
    # Init method: takes the same arguments as the superclass's method
    def __init__(self, node, pacman=None, blinky=None, level=0):
        Ghost.__init__(self, node, pacman, blinky, level)
        self.name = BLINKY
        self.color = RED
        self.direction = LEFT
        self.sprites = GhostSprites(self)

    # Scatter method: defines Blinky's goal during scatter periods
    def scatter(self):
        self.goal = Vector2(TILEWIDTH*NCOLS - TILEWIDTH*2, 0)

    # Reset method
    def reset(self, level):
        Entity.reset(self)
        self.direction = LEFT
        self.points = 200
        self.directionMethod = self.goalDirection
        self.mode.mainmode.timesModeChanged = 0
        self.mode.mainmode.scatter()
        self.mode.current = SCATTER
        self.normalMode(level)

# Definition of the Pinky subclass of Ghost
class Pinky(Ghost):
    # Init method
    def __init__(self, node, pacman=None, blinky=None, level=0):
        Ghost.__init__(self, node, pacman, blinky, level)
        self.name = PINKY
        self.color = PINK
        self.direction = DOWN
        self.sprites = GhostSprites(self)

    # Scatter method
    def scatter(self):
        self.goal = Vector2(TILEWIDTH*2, 0)

    # Chase method: targets the space four tile widths ahead of Pac-Man in his current facing direction
    def chase(self):
        self.goal = self.pacman.position + self.pacman.directions[self.pacman.direction] * TILEWIDTH * 4

    # Reset method
    def reset(self, level):
        Entity.reset(self)
        self.direction = DOWN
        self.points = 200
        self.directionMethod = self.goalDirection
        self.mode.mainmode.timesModeChanged = 0
        self.mode.mainmode.scatter()
        self.mode.current = SCATTER
        self.normalMode(level)

# Definition of the Inky subclass of Ghost
class Inky(Ghost):
    # Init method
    def __init__(self, node, pacman=None, blinky=None, level=0):
        Ghost.__init__(self, node, pacman, blinky, level)
        self.name = INKY
        self.color = CYAN
        self.direction = UP
        self.sprites = GhostSprites(self)

    # Scatter method
    def scatter(self):
        self.goal = Vector2(TILEWIDTH*NCOLS, TILEHEIGHT*NROWS - TILEHEIGHT)

    # Chase method: depends on both Pac-Man and Blinky
    def chase(self):
        vec1 = self.pacman.position + self.pacman.directions[self.pacman.direction] * TILEWIDTH * 2
        vec2 = (vec1 - self.blinky.position) * 2
        self.goal = self.blinky.position + vec2
    
    # Reset method
    def reset(self, level):
        Entity.reset(self)
        self.direction = UP
        self.points = 200
        self.directionMethod = self.goalDirection
        self.mode.mainmode.timesModeChanged = 0
        self.mode.mainmode.scatter()
        self.mode.current = SCATTER
        self.normalMode(level)

# Definition of the Clyde subclass of Ghost
class Clyde(Ghost):
    # Init method
    def __init__(self, node, pacman=None, blinky=None, level=0):
        Ghost.__init__(self, node, pacman, blinky, level)
        self.name = CLYDE
        self.color = ORANGE
        self.direction = UP
        self.sprites = GhostSprites(self)

    # Scatter method
    def scatter(self):
        self.goal = Vector2(0, TILEHEIGHT*NROWS - TILEHEIGHT)

    # Chase method: behaves like Blinky unless Pac-Man is within eight tile widths (Euclidean distance)
    def chase(self):
        d = self.pacman.position - self.position
        ds = d.magnitudeSquared()
        if ds <= (TILEWIDTH * 8)**2:
            self.scatter()
        else:
            self.goal = self.pacman.position

    # Reset method
    def reset(self, level):
        Entity.reset(self)
        self.direction = UP
        self.points = 200
        self.directionMethod = self.goalDirection
        self.mode.mainmode.timesModeChanged = 0
        self.mode.mainmode.scatter()
        self.mode.current = SCATTER
        self.normalMode(level)

# Definition of the ghost group class, a convenient container for the four ghosts
class GhostGroup:
    # Init method: takes a node, a Pac-Man object, and an optional level
    def __init__(self, node, pacman, level=0):
        self.level = level
        self.blinky = Blinky(node, pacman, level=self.level)
        self.pinky = Pinky(node, pacman, level=self.level)
        self.inky = Inky(node, pacman, self.blinky, level=self.level)
        self.clyde = Clyde(node, pacman, level=self.level)
        self.ghosts = [self.blinky, self.pinky, self.inky, self.clyde]

    # Iter method: allows the ghosts to be iterated over
    def __iter__(self):
        return iter(self.ghosts)
    
    # Update method
    def update(self, dt):
        for ghost in self:
            ghost.update(dt)

    # Start fright method
    def startFright(self, level=0):
        for ghost in self:
            ghost.startFright(level)
        self.resetPoints()

    # Set spawn node method
    def setSpawnNode(self, node):
        for ghost in self:
            ghost.setSpawnNode(node)

    # Update points method: updates points once Pac-Man has eaten a ghost
    def updatePoints(self):
        for ghost in self:
            ghost.points *= 2

    # Reset points method: used when the fright duration ends or Pac-Man resets the duration by eating another power pellet
    def resetPoints(self):
        for ghost in self:
            ghost.points = 200

    # Reset method
    def reset(self):
        for ghost in self:
            ghost.reset(self.level)

    # Hide method: hides all the ghosts
    def hide(self):
        for ghost in self:
            ghost.visible = False

    # Show method: shows all the ghosts
    def show(self):
        for ghost in self:
            ghost.visible = True

    # Render method: renders all the ghosts
    def render(self, screen):
        for ghost in self:
            ghost.render(screen)