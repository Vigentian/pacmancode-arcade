# Definition of the two-dimensional vector class Vector2
class Vector2:
    # Init method
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y
        self.threshold = 0.000001

    # Add method: makes vector addition convenient
    def __add__(self, other):
        return Vector2(self.x + other.x, self.y + other.y)
    
    # Sub method: makes vector subtraction convenient
    def __sub__(self, other):
        return Vector2(self.x - other.x, self.y - other.y)
    
    # Mul method: makes vector multiplication convenient
    def __mul__(self, scalar):
        return Vector2(scalar*self.x, scalar*self.y)
    
    # Div method: makes division by a scalar convenient
    def __div__(self, scalar):
        if scalar != 0:
            return Vector2(self.x/scalar, self.y/scalar)
        return None
    
    # Truediv method: see above
    def __truediv__(self, scalar):
        return self.__div__(scalar)
    
    # Eq method: makes equality comparisons convenient
    def __eq__(self, other):
        if abs(self.x - other.x) < self.threshold:
            if abs(self.y - other.y) < self.threshold:
                return True
        return False
    
    # Magnitude squared method: returns the square of the magnitude
    def magnitudeSquared(self):
        return self.x**2 + self.y**2
    
    # Magnitude method: uses the above to return the actual magnitude
    def magnitude(self):
        return (self.magnitudeSquared())**0.5
    
    # Copy method
    def copy(self):
        return Vector2(self.x, self.y)
    
    # As tuple method: returns the vector's components as a tuple
    def asTuple(self):
        return (self.x, self.y)
    
    # As int method: returns the vector's components as integers
    def asInt(self):
        return (int(self.x), int(self.y))
    
    # Str method: returns a printable string representation
    def __str__(self):
        return "<"+str(self.x)+", "+str(self.y)+">"