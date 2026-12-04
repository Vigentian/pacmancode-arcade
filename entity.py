import pygame
from pygame.locals import *
from vector import Vector2
from constants import *
from random import randint

# Definition of the Entity class, which Pac-Man, the ghosts, and fruits are derived from
class Entity:
    # Init method: takes a node to start on
    def __init__(self, node):
        self.name = None
        self.directions = {UP:Vector2(0, -1), LEFT:Vector2(-1, 0), DOWN:Vector2(0, 1), RIGHT:Vector2(1, 0), STOP:Vector2()}
        self.direction = STOP
        self.setSpeed(TICKRATE)
        self.radius = 5
        self.collideRadius = 2.5
        self.color = WHITE
        self.visible = True
        self.disablePortal = False
        self.goal = None
        self.directionMethod = self.goalDirection
        self.image = None
        self.setStartNode(node)

    # Set start node method: set the entity's starting node and position
    def setStartNode(self, node):
        self.node = node
        self.startNode = node
        self.target = node
        self.setPosition()

    # Set position method: set the entity's position to that of its node
    def setPosition(self):
        self.position = self.node.position.copy()

    # Update method: handles the entity's basic movement
    def update(self, dt):
        self.position += self.directions[self.direction]*self.speed*dt
        if self.overshotTarget():
            self.node = self.target
            directions = self.validDirections()
            # direction = self.randomDirection(directions)
            direction = self.directionMethod(directions)
            if not self.disablePortal:
                if self.node.neighbors[PORTAL] is not None:
                    self.node = self.node.neighbors[PORTAL]
            self.target = self.getNewTarget(direction)
            if self.target is not self.node:
                self.direction = direction
            else:
                self.target = self.getNewTarget(self.direction)
            self.setPosition()

    # Valid direction method: convenient method for checking if a direction is valid
    def validDirection(self, direction):
        if direction is not STOP:
            if self.name in self.node.access[direction]:
                if self.node.neighbors[direction] is not None:
                    return True
        return False
    
    # Valid directions method: convenient method for getting all valid directions
    def validDirections(self):
        directions = []
        for key in [UP, LEFT, DOWN, RIGHT]:
            if self.validDirection(key):
                if key != self.direction * -1:
                    directions.append(key)
        if len(directions) == 0:
            directions.append(self.direction * -1)
        return directions
    
    # Random direction method: chooses a random direction
    def randomDirection(self, directions):
        return directions[randint(0, len(directions)-1)]
    
    # Get new target method: get neighbors in valid directions
    def getNewTarget(self, direction):
        if self.validDirection(direction):
            return self.node.neighbors[direction]
        return self.node
    
    # Overshot target method: convenient method for checking overshooting
    def overshotTarget(self):
        if self.target is not None:
            vec1 = self.target.position - self.node.position
            vec2 = self.position - self.node.position
            node2Target = vec1.magnitudeSquared()
            node2Self = vec2.magnitudeSquared()
            return node2Self >= node2Target
        return False
    
    # Reverse direction method: convenient method for reversing direction
    def reverseDirection(self):
        self.direction *= -1
        temp = self.node
        self.node = self.target
        self.target = temp

    # Opposite direction method: convenient method for getting the opposite of the current direction
    def oppositeDirection(self, direction):
        if direction is not STOP:
            if direction == self.direction * -1:
                return True
        return False
    
    # Set speed method: sets the entity's speed
    def setSpeed(self, speed):
        self.speed = speed * TILEWIDTH / 8
 
    # Goal direction method: pathfinding algorithm for goal-oriented movement
    def goalDirection(self, directions):
        distances = []
        for direction in directions:
            vec = self.node.position + self.directions[direction]*TILEWIDTH - self.goal
            distances.append(vec.magnitudeSquared())
        index = distances.index(min(distances))
        return directions[index]
    
    # Set between nodes method: convenient method for setting the entity's position between two nodes
    def setBetweenNodes(self, direction):
        if self.node.neighbors[direction] is not None:
            self.target = self.node.neighbors[direction]
            self.position = (self.node.position + self.target.position) / 2.0

    # Reset method: resets the entity
    def reset(self):
        self.setStartNode(self.startNode)
        self.direction = STOP
        self.speed = TICKRATE
        self.visible = True

    # Render method: renders the entity to the screen
    def render(self, screen):
        if self.visible:
            if self.image is not None:
                adjust = Vector2(TILEWIDTH, TILEHEIGHT) / 2
                p = self.position - adjust
                screen.blit(self.image, p.asTuple())
            else: # Failsafe method for if there is no image using pygame's built-in circle drawing function
                p = self.position.asInt()
                pygame.draw.circle(screen, self.color, p, self.radius)