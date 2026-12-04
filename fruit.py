import pygame
from entity import Entity
from constants import *
from random import uniform
from sprites import FruitSprites

# Definition of the Fruit subclass of Entity
class Fruit(Entity):
    # Init method: takes a node and the level number (optional, defaults to 0)
    def __init__(self, node, level=0):
        Entity.__init__(self, node)
        self.name = FRUIT
        self.color = GREEN
        self.lifespan = uniform(9, 10)
        self.timer = 0
        self.destroy = False
        if level > len(FRUITTABLE) - 1:
            self.points = FRUITTABLE[len(FRUITTABLE) - 1][1]
        else:
            self.points = FRUITTABLE[level][1]
        self.setBetweenNodes(RIGHT)
        self.sprites = FruitSprites(self, level)

    # Update method: responsible for marking the fruit to be removed once its lifespan expires
    def update(self, dt):
        self.timer += dt
        if self.timer >= self.lifespan:
            self.destroy = True