import pygame
from vector import Vector2
from constants import *
from sprites import PointSprites

# Definition of the Points class, used for point values that appear during gameplay
class Points:
    # Init method
    def __init__(self, pts, x, y, time=None, id=None, visible=True):
        self.id = id
        self.pts = pts
        self.visible = visible
        self.position = Vector2(x, y)
        self.timer = 0
        self.lifespan = time
        self.image = None
        self.destroy = False
        self.type = 0
        if pts in [100, 300, 500, 700]:
            self.type = 1
        elif pts in [1000, 2000, 3000, 5000]:
            self.type = 2
        self.sprites = PointSprites(self, pts)

    # Update method: uses change in time to check if the points have exceeded their lifespan and should be removed
    def update(self, dt):
        if self.lifespan is not None:
            self.timer += dt
            if self.timer >= self.lifespan:
                self.timer = 0
                self.lifespan = None
                self.destroy = True

    # Render method
    def render(self, screen):
        if self.visible:
            if self.image is not None:
                if self.type == 1:
                    adjust = Vector2(TILEWIDTH, 0) / 2
                elif self.type == 2:
                    adjust = Vector2(3*TILEWIDTH, 0) / 2
                else:
                    adjust = Vector2(TILEWIDTH, TILEHEIGHT) / 2
                p = self.position - adjust
                screen.blit(self.image, p.asTuple())

# Definition of the points group class, a convenient container for points objects
class PointsGroup:
    # Init method
    def __init__(self):
        self.nextid = 10
        self.allpoints = {}

    # Add points method: add points to the group
    def addPoints(self, pts, x, y, time=None, id=None):
        self.nextid += 1
        self.allpoints[self.nextid] = Points(pts, x, y, time=time, id=id)
        return self.nextid
    
    # Remove points method: remove the specified ID from the group
    def removePoints(self, id):
        self.allpoints.pop(id)

    # Update method
    def update(self, dt):
        for tkey in list(self.allpoints.keys()):
            self.allpoints[tkey].update(dt)
            if self.allpoints[tkey].destroy:
                self.removePoints(tkey)

    # Show points method: show all points objects
    def showPoints(self, id):
        self.allpoints[id].visible = True

    # Render method
    def render(self, screen):
        for tkey in list(self.allpoints.keys()):
            self.allpoints[tkey].render(screen)