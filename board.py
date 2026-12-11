#Creates and manages the board, visited squares, and path
class KnightBoard:
    #Create a new empty board of size n x n
    def __init__ (self, n): #n is the size of the board
        self.n = n
        # 0 = unvisited, 1 = visited
        self.board = [
            [0 for _ in range(n)]
            for _ in range(n)
        ]
        #Stores the path of the knight
        self.path = []
    #Checks whether a coordinate is within the bounds of the board
    def is_inside_board(self, row, col): #row is x and col is y
        return (
            0 <= row < self.n and 0 <= col < self.n
        )
    #Checks if a square has been visited
    def is_visited(self, row, col):
        return self.board[row][col] == 1
    #Checks if the knight completed a tour (visited all squares)
    def is_tour_complete(self):
        return len(self.path) == self.n * self.n
    #Marks a square as visited and adds it to the path
    def visit_square(self, row, col):
        if not self.is_inside_board(row, col):
            raise ValueError("Square is out of bounds")
        if self.is_visited(row, col):
            raise ValueError("Square has already been visited")
        self.board[row][col] = 1
        self.path.append((row, col))
        return True
    #Marks a square as unvisited and removes it from the path
    #IMPORTANT: This function is used by backtracking algorithm
    def unvisit_square(self, row, col):
        if not self.is_inside_board(row, col):
            raise ValueError("Square is out of bounds")
        if not self.is_visited(row,col):
            raise ValueError("Square has not been visited")
        self.board[row][col] = 0
        self.path.pop()
        return True
    #Resets the board and path to their initial state
    def reset_board(self):
        self.board = [
            [0 for _ in range(self.n)]
            for _ in range(self.n)
        ]
        self.path = []
    #Prints the board with the path of the knight's moves
    def display_board(self):
        numbered_board = [[0 for _ in range(self.n)] for _ in range(self.n)]
        for step, (row, col) in enumerate(self.path, start=1):
            numbered_board[row][col] = step
        for row in numbered_board:
            print(" ".join(f"{cell:2}" for cell in row))
        
        print("Path:", self.path)