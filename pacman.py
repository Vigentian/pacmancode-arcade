import pygame
from pygame.locals import *
from vector import Vector2
from constants import *
from entity import Entity
from sprites import PacManSprites

# Definition of the Pac-Man subclass of Entity
class PacMan(Entity):
    # Init method
    def __init__(self, node):
        Entity.__init__(self, node)
        self.name = PACMAN
        self.color = YELLOW
        self.direction = LEFT
        self.setBetweenNodes(LEFT)
        self.alive = True
        self.timer = 0
        self.time = -1
        self.sprites = PacManSprites(self)

    # Reset method
    def reset(self):
        Entity.reset(self)
        self.direction = LEFT
        self.setBetweenNodes(LEFT)
        self.alive = True
        self.image = self.sprites.getStartImage()
        self.sprites.reset()

    # Die method
    def die(self):
        self.alive = False
        self.direction = STOP

    # Set position method
    def setPosition(self):
        self.position = self.node.position.copy()

    # Update method: handles Pac-Man's movement based on change in time
    def update(self, dt):
        self.timer += dt
        if self.timer >= self.time:
            self.time = -1
            self.position += self.directions[self.direction]*self.speed*dt
        if not self.alive or self.direction is not STOP:
            self.sprites.update(dt)
        direction = self.getValidKey()
        if self.overshotTarget():
            self.node = self.target
            if self.node.neighbors[PORTAL] is not None:
                self.node = self.node.neighbors[PORTAL]
            self.target = self.getNewTarget(direction)
            if self.target is not self.node:
                self.direction = direction
            else:
                self.target = self.getNewTarget(self.direction)
            if self.target is self.node:
                self.direction = STOP
            self.setPosition()
        else:
            if self.oppositeDirection(direction):
                self.reverseDirection()

    # Valid direction method: returns whether a direction is valid
    def validDirection(self, direction):
        if direction is not STOP:
            if self.node.neighbors[direction] is not None:
                return True
        return False
    
    # Get new target method: returns valid directions to move
    def getNewTarget(self, direction):
        if self.validDirection(direction):
            return self.node.neighbors[direction]
        return self.node

    # Get valid key method: gets a direction based on player input
    def getValidKey(self):
        key_pressed = pygame.key.get_pressed()
        if self.alive:
            if key_pressed[K_UP]:
                return UP
            if key_pressed[K_DOWN]:
                return DOWN
            if key_pressed[K_LEFT]:
                return LEFT
            if key_pressed[K_RIGHT]:
                return RIGHT
        return self.direction
    
    # Overshot target method
    def overshotTarget(self):
        if self.target is not None:
            vec1 = self.target.position - self.node.position
            vec2 = self.position - self.node.position
            node2Target = vec1.magnitudeSquared()
            node2Self = vec2.magnitudeSquared()
            return node2Self >= node2Target
        return False
    
    # Reverse direction method
    def reverseDirection(self):
        self.direction *= -1
        temp = self.node
        self.node = self.target
        self.target = temp

    # Opposite direction method
    def oppositeDirection(self, direction):
        if direction is not STOP:
            if direction == self.direction * -1:
                return True
        return False
    
    # Eat dots method: lets Pac-Man eat dots and stops him for some time when he does
    def eatDots(self, dotList):
        for dot in dotList:
            if self.collideCheck(dot):
                if dot.name == POWERPELLET:
                    self.time = 3/TICKRATE
                else:
                    self.time = 1/TICKRATE
                self.timer = 0
                return dot
        return None
    
    # Collide check method: check whether Pac-Man has collided with another entity
    def collideCheck(self, other):
        d = self.position - other.position
        dSquared = d.magnitudeSquared()
        rSquared = (self.collideRadius + other.collideRadius)**2
        if dSquared <= rSquared:
            return True
        return False
    
    # Collide ghost method: this is separate to enable the pass-through anomaly to still occur
    def collideGhost(self, ghost):
        selfTile = Vector2(self.position.x//TILEWIDTH, self.position.y//TILEHEIGHT)
        ghostTile = Vector2(ghost.position.x//TILEWIDTH, ghost.position.y//TILEHEIGHT)
        if selfTile == ghostTile:
            return True
        return False