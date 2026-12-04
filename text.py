import pygame
from vector import Vector2
from constants import *

# Definition of the text class, which is used for text labels
class Text:
    # Init method
    def __init__(self, text, color, x, y, size, time=None, id=None, visible=True):
        self.id = id
        self.text = text
        self.color = color
        self.size = size
        self.visible = visible
        self.position = Vector2(x, y)
        self.timer = 0
        self.lifespan = time
        self.label = None
        self.destroy = False
        self.setupFont("PressStart2P-Regular.ttf")
        self.createLabel()

    # Setup font method
    def setupFont(self, fontpath):
        self.font = pygame.font.Font(fontpath, self.size)

    # Create label method
    def createLabel(self):
        self.label = self.font.render(self.text, 1, self.color)

    # Set text method
    def setText(self, newtext):
        self.text = str(newtext)
        self.createLabel()

    # Update method: handles marking the text for deletion when its lifespan expires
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
            x, y = self.position.asTuple()
            screen.blit(self.label, (x, y))

# Definition of the text group class, a convenient container for text objects
class TextGroup:
    # Init method
    def __init__(self):
        self.nextid = 10
        self.alltext = {}
        self.setupText()
        self.showText(READYTXT)
    
    # Add text method
    def addText(self, text, color, x, y, size, time=None, id=None):
        self.nextid += 1
        self.alltext[self.nextid] = Text(text, color, x, y, size, time=time, id=id)
        return self.nextid
    
    # Remove text method
    def removeText(self, id):
        self.alltext.pop(id)

    # Setup text method: sets up the text used in the game
    def setupText(self):
        size = TILEHEIGHT
        self.alltext[SCORETXT] = Text("00".rjust(6), WHITE, TILEWIDTH, TILEHEIGHT, size)
        self.alltext[SCORELABEL] = Text("1UP", WHITE, 3*TILEWIDTH, 0, size)
        self.alltext[READYTXT] = Text("READY!", YELLOW, 11*TILEWIDTH, 20*TILEHEIGHT, size, visible=False)
        self.alltext[PAUSETXT] = Text("PAUSE", YELLOW, 11.625*TILEWIDTH, 20*TILEHEIGHT, size, visible=False)
        self.alltext[GAMEOVERTXT] = Text("GAME  OVER", RED, 9.125*TILEWIDTH, 20*TILEHEIGHT, size, visible=False)

    # Update method
    def update(self, dt):
        for tkey in list(self.alltext.keys()):
            self.alltext[tkey].update(dt)
            if self.alltext[tkey].destroy:
                self.removeText(tkey)

    # Show text method
    def showText(self, id):
        self.hideText()
        self.alltext[id].visible = True

    # Hide text method: hides all but the score
    def hideText(self):
        self.alltext[READYTXT].visible = False
        self.alltext[PAUSETXT].visible = False
        self.alltext[GAMEOVERTXT].visible = False

    # Update score method: updates the score display
    def updateScore(self, score):
        self.updateText(SCORETXT, str(score).rjust(6))

    # Update text method
    def updateText(self, id, value):
        if id in self.alltext.keys():
            self.alltext[id].setText(value)

    # Render method
    def render(self, screen):
        for tkey in list(self.alltext.keys()):
            self.alltext[tkey].render(screen)