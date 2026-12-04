import pygame
from vector import Vector2
from constants import *

# Definition of the node class, which entities use to manage their movement
class Node:
    # Init method: takes a pair of coordinates
    def __init__(self, x, y):
        self.position = Vector2(x, y)
        self.neighbors = {UP:None, DOWN:None, LEFT:None, RIGHT:None, PORTAL:None}
        self.access = {UP:[PACMAN, BLINKY, PINKY, INKY, CLYDE, FRUIT],
                       DOWN:[PACMAN, BLINKY, PINKY, INKY, CLYDE, FRUIT],
                       LEFT:[PACMAN, BLINKY, PINKY, INKY, CLYDE, FRUIT],
                       RIGHT:[PACMAN, BLINKY, PINKY, INKY, CLYDE, FRUIT]}

    # Deny access method: denies an entity access to the node from a specified direction
    def denyAccess(self, direction, entity):
        if entity.name in self.access[direction]:
            self.access[direction].remove(entity.name)

    # Allow access method: the inverse of the previous
    def allowAccess(self, direction, entity):
        if entity.name not in self.access[direction]:
            self.access[direction].append(entity.name)

    # Render method: left unused, but it's useful as a failsafe
    def render(self, screen):
        for n in self.neighbors.keys():
            if self.neighbors[n] is not None:
                line_start = self.position.asTuple()
                line_end = self.neighbors[n].position.asTuple()
                pygame.draw.line(screen, WHITE, line_start, line_end, 2)
                pygame.draw.circle(screen, RED, self.position.asInt(), 6)

# Definition of the node group class, a convenient container for nodes
class NodeGroup:
    # Init method: takes a level
    def __init__(self, level):
        self.level = level
        self.nodesLUT = {}
        self.nodeSymbols = ['+', 'P', 'n']
        self.pathSymbols = ['.', '-', '|', 'p']
        data = self.readMaze(level)
        self.createNodeTable(data)
        self.connectHorizontally(data)
        self.connectVertically(data)
        self.homekey = None

    # Read maze method: gets the characters in a maze
    def readMaze(self, maze):
        return [elements.split() for elements in maze.strip().split("\n")]
    
    # Create node table method: creates a table of nodes from the data read from a maze
    def createNodeTable(self, data, xoffset=0, yoffset=0):
        for row in list(range(len(data))):
            for col in list(range(len(data[0]))):
                if data[row][col] in self.nodeSymbols:
                    x, y = self.constructKey(col+xoffset, row+yoffset)
                    self.nodesLUT[(x, y)] = Node(x, y)

    # Construct key method
    def constructKey(self, x, y):
        return x * TILEWIDTH, y * TILEHEIGHT

    # Connect horizontally method: connects the nodes horizontally
    def connectHorizontally(self, data, xoffset=0, yoffset=0):
        for row in list(range(len(data))):
            key = None
            for col in list(range(len(data[0]))):
                if data[row][col] in self.nodeSymbols:
                    if key is None:
                        key = self.constructKey(col+xoffset, row+yoffset)
                    else:
                        otherkey = self.constructKey(col+xoffset, row+yoffset)
                        self.nodesLUT[key].neighbors[RIGHT] = self.nodesLUT[otherkey]
                        self.nodesLUT[otherkey].neighbors[LEFT] = self.nodesLUT[key]
                        key = otherkey
                elif data[row][col] not in self.pathSymbols:
                    key = None

    # Transpose method: convenient way to transpose the data
    def transpose(data):
        res = []
        for col in range(len(data[0])):
            res.append([])
            for row in range(len(data)):
                res[col].append(data[row][col])
        return res
    
    # Connect vertically method: connects the nodes vertically
    def connectVertically(self, data, xoffset=0, yoffset=0):
        dataT = NodeGroup.transpose(data)
        for col in list(range(len(dataT))):
            key = None
            for row in list(range(len(dataT[0]))):
                if dataT[col][row] in self.nodeSymbols:
                    if key is None:
                        key = self.constructKey(col+xoffset, row+yoffset)
                    else:
                        otherkey = self.constructKey(col+xoffset, row+yoffset)
                        self.nodesLUT[key].neighbors[DOWN] = self.nodesLUT[otherkey]
                        self.nodesLUT[otherkey].neighbors[UP] = self.nodesLUT[key]
                        key = otherkey
                elif dataT[col][row] not in self.pathSymbols:
                    key = None

    # Get node from pixels method: get a node from screen coordinates
    def getNodeFromPixels(self, xpixel, ypixel):
        if (xpixel, ypixel) in self.nodesLUT.keys():
            return self.nodesLUT[(xpixel, ypixel)]
        return None
    
    # Get node from tiles method: get a node from tile coordinates
    def getNodeFromTiles(self, col, row):
        x, y = self.constructKey(col, row)
        if (x, y) in self.nodesLUT.keys():
            return self.nodesLUT[(x, y)]
        return None
    
    # Get start temp node method: meant only for temporary use
    def getStartTempNode(self):
        nodes = list(self.nodesLUT.values())
        return nodes[0]
    
    # Set portal pair method: creates a pair of portals
    def setPortalPair(self, pair1, pair2):
        key1 = self.constructKey(*pair1)
        key2 = self.constructKey(*pair2)
        if key1 in self.nodesLUT.keys() and key2 in self.nodesLUT.keys():
            self.nodesLUT[key1].neighbors[PORTAL] = self.nodesLUT[key2]
            self.nodesLUT[key2].neighbors[PORTAL] = self.nodesLUT[key1]

    # Create home nodes method: sets up the ghost house nodes
    def createHomeNodes(self, xoffset, yoffset):
        homedata = [['X', 'X', '+', 'X', 'X'],
                    ['X', 'X', '.', 'X', 'X'],
                    ['+', 'X', '.', 'X', '+'],
                    ['+', '.', '+', '.', '+'],
                    ['+', 'X', 'X', 'X', '+']]
        self.createNodeTable(homedata, xoffset, yoffset)
        self.connectHorizontally(homedata, xoffset, yoffset)
        self.connectVertically(homedata, xoffset, yoffset)
        self.homekey = self.constructKey(xoffset+2, yoffset)
        return self.homekey
    
    # Connect home nodes method: connects the ghost house nodes to the maze
    def connectHomeNodes(self, homekey, otherkey, direction):
        key = self.constructKey(*otherkey)
        self.nodesLUT[homekey].neighbors[direction] = self.nodesLUT[key]
        self.nodesLUT[key].neighbors[direction*-1] = self.nodesLUT[homekey]

    # Deny access method: denies access to the node at the given tile coordinates for the given entity from the given direction
    def denyAccess(self, col, row, direction, entity):
        node = self.getNodeFromTiles(col, row)
        if node is not None:
            node.denyAccess(direction, entity)

    # Allow access method: the inverse of the above
    def allowAccess(self, col, row, direction, entity):
        node = self.getNodeFromTiles(col, row)
        if node is not None:
            node.allowAccess(direction, entity)

    # Deny access list method: denies access to multiple entities at once
    def denyAccessList(self, col, row, direction, entities):
        for entity in entities:
            self.denyAccess(col, row, direction, entity)

    # Allow access list method: the inverse of the above
    def allowAccessList(self, col, row, direction, entities):
        for entity in entities:
            self.allowAccess(col, row, direction, entity)

    # Deny home access method: denies access to the ghost house
    def denyHomeAccess(self, entity):
        self.nodesLUT[self.homekey].denyAccess(DOWN, entity)

    # Allow home access method: the inverse of the above
    def allowHomeAccess(self, entity):
        self.nodesLUT[self.homekey].allowAccess(DOWN, entity)

    # Deny home access list method: denies access to the home to multiple entities at once
    def denyHomeAccessList(self, entities):
        for entity in entities:
            self.denyHomeAccess(entity)

    # Allow home access list method: the inverse of the above
    def allowHomeAccessList(self, entities):
        for entity in entities:
            self.allowHomeAccess(entity)

    # Render method
    def render(self, screen):
        for node in self.nodesLUT.values():
            node.render(screen)