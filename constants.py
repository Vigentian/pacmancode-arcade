# Tile constants
TILEWIDTH = 8
TILEHEIGHT = 8
# Screen parameter constants
NROWS = 36
NCOLS = 28
SCREENWIDTH = NCOLS*TILEWIDTH
SCREENHEIGHT = NROWS*TILEHEIGHT
SCREENSIZE = (SCREENWIDTH, SCREENHEIGHT)
# Framerate constant
TICKRATE = 60.606061
# Color constants
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
WHITE = (222, 222, 255)
TAN = (255, 183, 174)
RED = (255, 0, 0)
PINK = (255, 183, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 183, 81)
GREEN = (0, 255, 0)

# Direction constants
STOP = 0
UP = 1
DOWN = -1
LEFT = -2
RIGHT = 2
PORTAL = 3

# Name constants
PACMAN = 0
DOT = 1
POWERPELLET = 2
GHOST = 3
BLINKY = 4
PINKY = 5
INKY = 6
CLYDE = 7
FRUIT = 8

# Fruit table by level; each entry contains the sprite's position on the sprite sheet and the point value of the fruit
FRUITTABLE = [[(16, 8), 100], [(18, 8), 300], [(20, 8), 500], [(20, 8), 500], [(22, 8), 700], [(22, 8), 700], [(24, 8), 1000], [(24, 8), 1000], [(26, 8), 2000], [(26, 8), 2000], [(16, 10), 3000], [(16, 10), 3000], [(18, 10), 5000]]
# Pac-Man speed table by level, expressed as a coefficient of TICKRATE
PACSPEEDTABLE = [1, 1.125, 1.125, 1.125, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.25, 1.125]
# Pac-Man fright mode speed table by level, expressed as a coefficient of TICKRATE
PACFRIGHTSPEEDTABLE = [1.125, 1.1875, 1.1875, 1.1875, 1.25]
# Ghosts speed table by level, expressed as a coefficient of TICKRATE
GHOSTSPEEDTABLE = [0.9375, 1.0625, 1.0625, 1.0625, 1.1875]
# Ghosts tunnel speed table by level, expressed as a coefficient of TICKRATE
GHOSTTUNNELSPEEDTABLE = [0.5, 0.5625, 0.5625, 0.5625, 0.625]
# Ghosts fright mode speed table by level, expressed as a coefficient of TICKRATE
GHOSTFRIGHTSPEEDTABLE = [0.625, 0.6875, 0.6875, 0.6875, 0.75]
# Ghosts fright mode time table by level, expressed in seconds
GHOSTFRIGHTTIMETABLE = [6, 5, 4, 3, 2, 5, 2, 2, 1, 5, 2, 1, 1, 3, 1, 1, 0, 1, 0]
# Blinky "Cruise Elroy" speed table by level; each entry contains two numbers since speed changes twice per level; expressed as a coefficient of TICKRATE
ELROYSPEEDTABLE = [[1, 1.0625], [1.125, 1.1875], [1.125, 1.1875], [1.125, 1.1875], [1.25, 1.3125]]
# Blinky "Cruise Elroy" dots threshold table by level; each entry contains two integers since speed changes twice per level
ELROYDOTSTABLE = [[20, 10], [30, 15], [40, 20], [40, 20], [40, 20], [50, 25], [50, 25], [50, 25], [60, 30], [60, 30], [60, 30], [80, 40], [80, 40], [80, 40], [100, 50], [100, 50], [100, 50], [100, 50], [120, 60]]
# Ghosts mode change time table by level, expressed in seconds; each level has eight entries, and the last chase period is always indefinite
MODETIMESTABLE = [[7, 20, 7, 20, 5, 20, 5, float('inf')], [7, 20, 7, 20, 5, 1033, 1/TICKRATE, float('inf')], [7, 20, 7, 20, 5, 1033, 1/TICKRATE, float('inf')], [7, 20, 7, 20, 5, 1033, 1/TICKRATE, float('inf')], [5, 20, 5, 20, 5, 1037, 1/TICKRATE, float('inf')]]

# Mode constants
SCATTER = 0
CHASE = 1
FRIGHTENED = 2
SPAWN = 3

# Text constants
SCORETXT = 0
SCORELABEL = 1
READYTXT = 2
PAUSETXT = 3
GAMEOVERTXT = 4