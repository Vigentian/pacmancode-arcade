# Honors project for MATH 3430: Pac-Man in PyGame
# Based on the "Pacmancode" project: https://pacmancode.com/

import pygame
from pygame.locals import *
from constants import *
from pacman import PacMan
from nodes import NodeGroup
from mazedata import MazeData, mazedict
from dots import DotGroup
from ghosts import GhostGroup
from fruit import Fruit
from pauser import Pause
from text import TextGroup
from points import PointsGroup
from sprites import LifeSprites, MazeSprites, FruitCounterSprites

# Definition of the game controller class
class GameController:
    # Init method
    def __init__(self):
        pygame.mixer.init()
        pygame.init()
        self.screen = pygame.display.set_mode(SCREENSIZE, SCALED, 32)
        self.background = None
        self.background_norm = None
        self.background_flash = None
        self.clock = pygame.time.Clock()
        self.fruit = None
        self.pause = Pause(True)
        self.level = 0
        self.lives = 4
        self.extraLifeAwarded = False
        self.score = 0
        self.textgroup = TextGroup()
        self.pointsgroup = PointsGroup()
        self.lifesprites = LifeSprites(self.lives)
        self.fruitcounter = FruitCounterSprites(self.level)
        self.flashBG = False
        self.flashTime = 0.2
        self.flashTimer = 0
        self.mazedata = MazeData()
        self.sounds = self.initSounds()
        self.dotSound = False
        self.currentMusic = None
        self.playerDiedThisLevel = False
        self.dotsEatenAfterDeath = 0
        self.dotTimer = 0
        self.elroyDots1 = ELROYDOTSTABLE[0][0]
        self.elroyDots2 = ELROYDOTSTABLE[0][1]
        self.elroySpeed1 = ELROYSPEEDTABLE[0][0]
        self.elroySpeed2 = ELROYSPEEDTABLE[0][1]

    # Init sounds method: initialize sounds for later playback
    def initSounds(self):
        sounds = {}
        sounds["death"] = pygame.mixer.Sound("death.wav")
        sounds["dot1"] = pygame.mixer.Sound("eat_dot_0.wav")
        sounds["dot2"] = pygame.mixer.Sound("eat_dot_1.wav")
        sounds["extend"] = pygame.mixer.Sound("extend.wav")
        sounds["fruit"] = pygame.mixer.Sound("eat_fruit.wav")
        sounds["ghost"] = pygame.mixer.Sound("eat_ghost.wav")
        sounds["start"] = pygame.mixer.Sound("start.wav")
        return sounds
    
    # Change music method: utility method for changing music
    def changeMusic(self, name):
        if self.currentMusic is not None and self.currentMusic != name:
            self.currentMusic = name
            pygame.mixer.music.load(name)
            pygame.mixer.music.play(-1)
            if self.pause.paused:
                pygame.mixer.music.pause()

    # Restart game method
    def restartGame(self):
        self.lives = 4
        self.extraLifeAwarded = False
        self.playerDiedThisLevel = False
        self.level = 0
        self.pause.paused = True
        self.fruit = None
        self.score = 0
        self.textgroup.updateScore(self.score)
        self.textgroup.showText(READYTXT)
        self.lifesprites.resetLives(self.lives)
        self.fruitcounter.resetFruits(self.level)
        self.startGame()

    # Reset level method
    def resetLevel(self):
        self.playerDiedThisLevel = True
        self.dotsEatenAfterDeath = 0
        self.dotTimer = 0
        self.pause.paused = True
        pygame.mixer.music.pause()
        self.lifesprites.removeImage()
        self.lives -= 1
        self.pacman.reset()
        self.ghosts.reset()
        self.fruitcounter.resetFruits(self.level)
        self.ghosts.blinky.direction = LEFT
        self.ghosts.pinky.direction = DOWN
        self.ghosts.inky.direction = UP
        self.ghosts.clyde.direction = UP
        self.ghosts.pinky.startNode.denyAccess(UP, self.ghosts.pinky)
        self.ghosts.inky.startNode.denyAccess(RIGHT, self.ghosts.inky)
        self.ghosts.clyde.startNode.denyAccess(LEFT, self.ghosts.clyde)
        self.fruit = None
        self.textgroup.showText(READYTXT)

    # Next level method
    def nextLevel(self):
        self.showEntities()
        self.pacman.reset()
        self.level += 1
        self.playerDiedThisLevel = False
        if self.level > len(PACSPEEDTABLE) - 1:
            self.pacman.setSpeed(PACSPEEDTABLE[len(PACSPEEDTABLE) - 1]*TICKRATE)
        else:
            self.pacman.setSpeed(PACSPEEDTABLE[self.level]*TICKRATE)
        self.ghosts.reset()
        if self.level > len(ELROYDOTSTABLE) - 1:
            self.elroyDots1 = ELROYDOTSTABLE[len(ELROYDOTSTABLE) - 1][0]
            self.elroyDots2 = ELROYDOTSTABLE[len(ELROYDOTSTABLE) - 1][1]
        else:
            self.elroyDots1 = ELROYDOTSTABLE[self.level][0]
            self.elroyDots2 = ELROYDOTSTABLE[self.level][1]
        if self.level > len(ELROYSPEEDTABLE) - 1:
            self.elroySpeed1 = ELROYSPEEDTABLE[len(ELROYSPEEDTABLE) - 1][0]
            self.elroySpeed2 = ELROYSPEEDTABLE[len(ELROYSPEEDTABLE) - 1][1]
        else:
            self.elroySpeed1 = ELROYSPEEDTABLE[self.level][0]
            self.elroySpeed2 = ELROYSPEEDTABLE[self.level][1]
        self.fruitcounter.resetFruits(self.level)
        self.pause.paused = True
        self.fruit = None
        self.textgroup.showText(READYTXT)
        self.startGame()

    # Set background method: sets up the maze background
    def setBackground(self):
        self.background_norm = pygame.surface.Surface(SCREENSIZE).convert()
        self.background_norm.fill(BLACK)
        self.background_flash = pygame.surface.Surface(SCREENSIZE).convert()
        self.background_flash.fill(BLACK)
        self.background_norm = self.mazesprites.constructBackground(self.background_norm, self.level%7)
        self.background_flash = self.mazesprites.constructBackground(self.background_flash, 7)
        self.flashBG = False
        self.background = self.background_norm

    # Start game method
    def startGame(self):
        self.mazedata.loadMaze(self.level)
        self.mazesprites = MazeSprites(mazedict[self.mazedata.obj.name], mazedict[self.mazedata.obj.name+"_rotation"])
        self.setBackground()
        self.nodes = NodeGroup(mazedict[self.mazedata.obj.name])
        self.mazedata.obj.setPortalPairs(self.nodes)
        self.mazedata.obj.connectHomeNodes(self.nodes)
        self.pacman = PacMan(self.nodes.getNodeFromTiles(*self.mazedata.obj.pacmanStart))
        self.dots = DotGroup(mazedict[self.mazedata.obj.name])
        self.ghosts = GhostGroup(self.nodes.getStartTempNode(), self.pacman, self.level)
        self.ghosts.blinky.setStartNode(self.nodes.getNodeFromTiles(*self.mazedata.obj.addOffset(2, 0)))
        self.ghosts.pinky.setStartNode(self.nodes.getNodeFromTiles(*self.mazedata.obj.addOffset(2, 3)))
        self.ghosts.inky.setStartNode(self.nodes.getNodeFromTiles(*self.mazedata.obj.addOffset(0, 3)))
        self.ghosts.clyde.setStartNode(self.nodes.getNodeFromTiles(*self.mazedata.obj.addOffset(4, 3)))
        self.ghosts.setSpawnNode(self.nodes.getNodeFromTiles(*self.mazedata.obj.addOffset(2, 3)))
        for ghost in self.ghosts:
            if self.level > len(GHOSTSPEEDTABLE) - 1:
                ghost.setSpeed(GHOSTSPEEDTABLE[len(GHOSTSPEEDTABLE) - 1]*TICKRATE)
            else:
                ghost.setSpeed(GHOSTSPEEDTABLE[self.level]*TICKRATE)
        self.nodes.denyHomeAccess(self.pacman)
        self.nodes.denyHomeAccessList(self.ghosts)
        if self.level == 0:
            self.ghosts.inky.startNode.denyAccess(RIGHT, self.ghosts.inky)
        if self.level < 2:
            self.ghosts.clyde.startNode.denyAccess(LEFT, self.ghosts.clyde)
        self.mazedata.obj.denyGhostsAccess(self.ghosts, self.nodes)
        if self.level == 0:
            pygame.mixer.Sound.play(self.sounds["start"])
        self.dotSound = False
        self.dotTimer = 0
        pygame.mixer.music.load("siren0.wav")
        self.currentMusic = "siren0"

    # Update method
    def update(self):
        dt = self.clock.tick(TICKRATE)/1000.0
        if self.level < 4 and self.dotTimer > 4:
            self.releaseGhost()
        elif self.dotTimer > 3:
            self.releaseGhost()
        self.textgroup.update(dt)
        self.pointsgroup.update(dt)
        if not self.pause.paused:
            self.dotTimer += dt
            self.dots.update(dt)
            if self.fruit is not None:
                self.fruit.update(dt)
            self.checkElroy()
            self.checkDotEvents()
            self.checkGhostEvents()
            self.checkFruitEvents()
        if self.pacman.alive:
            if not self.pause.paused:
                self.pacman.update(dt)
                self.ghosts.update(dt)
        else:
            self.pacman.update(dt)
        if self.flashBG:
            self.flashTimer += dt
            if self.flashTimer >= self.flashTime:
                self.flashTimer = 0
                if self.background == self.background_norm:
                    self.background = self.background_flash
                else:
                    self.background = self.background_norm
        afterPauseMethod = self.pause.update(dt)
        if afterPauseMethod is not None:
            afterPauseMethod()
        self.checkEvents()
        self.render()

    # Release ghost method: utility method for releasing the most preferred ghost
    def releaseGhost(self):
        if self.ghosts.pinky.name not in self.ghosts.pinky.startNode.access[UP]:
            self.ghosts.pinky.startNode.allowAccess(UP, self.ghosts.pinky)
        elif self.ghosts.inky.name not in self.ghosts.inky.startNode.access[RIGHT]:
            self.ghosts.inky.startNode.allowAccess(RIGHT, self.ghosts.inky)
        elif self.ghosts.clyde.name not in self.ghosts.clyde.startNode.access[LEFT]:
            self.ghosts.clyde.startNode.allowAccess(LEFT, self.ghosts.clyde)
        self.dotTimer = 0

    # Update score method: handles updating the score and awarding the extra life
    def updateScore(self, points):
        self.score += points
        self.textgroup.updateScore(self.score)
        if self.score >= 10000 and self.extraLifeAwarded == False:
            self.extraLifeAwarded = True
            self.lives += 1
            self.lifesprites.resetLives(self.lives)
            pygame.mixer.Sound.play(self.sounds["extend"])

    # Check events method
    def checkEvents(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                exit()
            elif event.type == KEYDOWN:
                if event.key == K_SPACE:
                    if self.pacman.alive and not self.flashBG:
                        pygame.mixer.music.pause()
                        pygame.mixer.Sound.stop(self.sounds["start"])
                        self.pause.setPause(playerPaused=True)
                        if not self.pause.paused:
                            pygame.mixer.music.unpause()
                            self.textgroup.hideText()
                            self.showEntities()
                        else:
                            pygame.mixer.music.pause()
                            self.textgroup.showText(PAUSETXT)
                            self.hideEntities()
                elif event.key == K_ESCAPE: # Debug "rack test" function (level skip)
                    if self.pacman.alive and not self.flashBG and not self.pause.paused:
                        self.ghosts.hide()
                        self.flashBG = True
                        self.pause.setPause(pauseTime=2, func=self.nextLevel)

    # Check Elroy method: handles Blinky's "Cruise Elroy" behavior
    def checkElroy(self):
        if self.ghosts.clyde.name in self.ghosts.clyde.startNode.access[LEFT] and self.ghosts.blinky.mode.current in [SCATTER, CHASE]:
                if len(self.dots.dotList) <= self.elroyDots2:
                    self.ghosts.blinky.setSpeed(self.elroySpeed2*TICKRATE)
                    self.ghosts.blinky.chase()
                elif len(self.dots.dotList) <= self.elroyDots1:
                    self.ghosts.blinky.setSpeed(self.elroySpeed1*TICKRATE)
                    self.ghosts.blinky.chase()

    # Check dot events method: handles eating dots, fright start, and releasing ghosts from the house
    def checkDotEvents(self):
        dot = self.pacman.eatDots(self.dots.dotList)
        if dot:
            self.dotTimer = 0
            if self.dotSound == False:
                pygame.mixer.Sound.play(self.sounds["dot1"])
            else:
                pygame.mixer.Sound.play(self.sounds["dot2"])
            self.dotSound = not self.dotSound
            self.dots.numEaten += 1
            self.updateScore(dot.points)
            if self.playerDiedThisLevel == False:
                if self.level == 0:
                    if self.dots.numEaten == 30:
                        self.ghosts.inky.startNode.allowAccess(RIGHT, self.ghosts.inky)
                    if self.dots.numEaten == 90:
                        self.ghosts.clyde.startNode.allowAccess(LEFT, self.ghosts.clyde)
                elif self.level == 1:
                    if self.dots.numEaten == 50:
                        self.ghosts.clyde.startNode.allowAccess(LEFT, self.ghosts.clyde)
            else:
                self.dotsEatenAfterDeath += 1
                if self.dotsEatenAfterDeath == 7:
                    self.ghosts.pinky.startNode.allowAccess(UP, self.ghosts.pinky)
                if self.dotsEatenAfterDeath == 17:
                    self.ghosts.inky.startNode.allowAccess(RIGHT, self.ghosts.inky)
                if self.dotsEatenAfterDeath == 32:
                    self.ghosts.clyde.startNode.allowAccess(LEFT, self.ghosts.clyde)
            self.dots.dotList.remove(dot)
            if dot.name == POWERPELLET:
                self.ghosts.startFright(self.level)
            if self.dots.isEmpty():
                self.ghosts.hide()
                self.flashBG = True
                self.pause.setPause(pauseTime=2, func=self.nextLevel)

    # Check ghost events method: handles Pac-Man eating or dying to ghosts
    def checkGhostEvents(self):
        for ghost in self.ghosts:
            if self.pacman.collideGhost(ghost):
                if ghost.mode.current is FRIGHTENED:
                    pygame.mixer.Sound.play(self.sounds["ghost"])
                    self.pacman.visible = False
                    ghost.visible = False
                    self.updateScore(ghost.points)
                    # self.textgroup.addText(str(ghost.points), CYAN, ghost.position.x, ghost.position.y, 8, time=0.75)
                    self.pointsgroup.addPoints(ghost.points, ghost.position.x, ghost.position.y, time=0.75)
                    self.ghosts.updatePoints()
                    self.pause.setPause(pauseTime=0.75, func=self.showEntities)
                    ghost.startSpawn()
                    self.nodes.allowHomeAccess(ghost)
                elif ghost.mode.current is not SPAWN:
                    if self.pacman.alive:
                        self.ghosts.hide()
                        pygame.mixer.Sound.play(self.sounds["death"])
                        self.pacman.die()
                        if self.lives <= 0:
                            self.textgroup.showText(GAMEOVERTXT)
                            self.pause.setPause(pauseTime=4, func=self.restartGame)
                        else:
                            self.pause.setPause(pauseTime=3, func=self.resetLevel)
            mode_list = []
            for ghost in self.ghosts:
                mode_list.append(ghost.mode.current)
            mode_set = set(mode_list) # Set up the mode set
            if SPAWN in mode_set:
                self.changeMusic("eyes.wav")
            elif FRIGHTENED in mode_set:
                self.changeMusic("fright.wav")
                if self.level > len(PACFRIGHTSPEEDTABLE) - 1:
                    self.pacman.setSpeed(PACFRIGHTSPEEDTABLE[len(PACFRIGHTSPEEDTABLE) - 1]*TICKRATE)
                else:
                    self.pacman.setSpeed(PACFRIGHTSPEEDTABLE[self.level]*TICKRATE)
            else:
                self.changeMusic("siren0.wav")
                if self.level > len(PACSPEEDTABLE) - 1:
                    self.pacman.setSpeed(PACSPEEDTABLE[len(PACSPEEDTABLE) - 1]*TICKRATE)
                else:
                    self.pacman.setSpeed(PACSPEEDTABLE[self.level]*TICKRATE)

    # Check fruit events method: handles spawning and despawning the fruit and it getting eaten
    def checkFruitEvents(self):
        if self.dots.numEaten == 70 or self.dots.numEaten == 170:
            if self.fruit is None:
                self.fruit = Fruit(self.nodes.getNodeFromTiles(*self.mazedata.obj.fruitStart), self.level)
        if self.fruit is not None:
            if self.pacman.collideCheck(self.fruit):
                self.updateScore(self.fruit.points)
                # self.textgroup.addText(str(self.fruit.points), PINK, self.fruit.position.x, self.fruit.position.y, 8, time=2)
                self.pointsgroup.addPoints(self.fruit.points, self.fruit.position.x, self.fruit.position.y, time=2)
                self.fruit = None
                pygame.mixer.Sound.play(self.sounds["fruit"])
            elif self.fruit.destroy:
                self.fruit = None

    # Show entities method
    def showEntities(self):
        self.pacman.visible = True
        self.ghosts.show()

    # Hide entities method
    def hideEntities(self):
        self.pacman.visible = False
        self.ghosts.hide()

    # Render method: handles rendering everything to the screen
    def render(self):
        self.screen.blit(self.background, (0,0))
        self.dots.render(self.screen)
        if self.fruit is not None:
            self.fruit.render(self.screen)
        self.pacman.render(self.screen)
        self.ghosts.render(self.screen)
        self.textgroup.render(self.screen)
        self.pointsgroup.render(self.screen)
        for i in range(len(self.lifesprites.images)):
            x = self.lifesprites.images[i].get_width() * i + 2*TILEWIDTH
            y = SCREENHEIGHT - self.lifesprites.images[i].get_height()
            self.screen.blit(self.lifesprites.images[i], (x, y))
        for i in range(len(self.fruitcounter.images)):
            x = SCREENWIDTH - self.fruitcounter.images[i].get_width() - 2*TILEWIDTH - 2*TILEWIDTH*i
            # x = self.fruitcounter.images[i].get_width() * -i - 2*TILEWIDTH
            y = SCREENHEIGHT - self.fruitcounter.images[i].get_height()
            self.screen.blit(self.fruitcounter.images[i], (x, y))
        pygame.display.update()

# Driver code
if __name__ == "__main__":
    game = GameController()
    game.startGame()
    while True:
        game.update()
