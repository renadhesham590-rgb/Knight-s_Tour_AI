#Creates and manages the board, visited squares, and path
class KnightBoard:
    
    def __init__ (self, n):
        self.n = n
        
        self.board = [
            [0 for _ in range(n)]
            for _ in range(n)
        ]
        
        self.path = []
    
    def is_inside_board(self, row, col):
        return (
            0 <= row < self.n and 0 <= col < self.n
        )
    
    def is_visited(self, row, col):
        return self.board[row][col] == 1
    
    def is_tour_complete(self):
        return len(self.path) == self.n * self.n
    
    def visit_square(self, row, col):
        if not self.is_inside_board(row, col):
            raise ValueError("Square is out of bounds")
        if self.is_visited(row, col):
            raise ValueError("Square has already been visited")
        self.board[row][col] = 1
        self.path.append((row, col))
        return True
    
    def unvisit_square(self, row, col):
        if not self.is_inside_board(row, col):
            raise ValueError("Square is out of bounds")
        if not self.is_visited(row,col):
            raise ValueError("Square has not been visited")
        self.board[row][col] = 0
        self.path.pop()
        return True
    
    def reset_board(self):
        self.board = [
            [0 for _ in range(self.n)]
            for _ in range(self.n)
        ]
        self.path = []
    
    def display_board(self):
        numbered_board = [[0 for _ in range(self.n)] for _ in range(self.n)]
        for step, (row, col) in enumerate(self.path, start=1):
            numbered_board[row][col] = step
        for row in numbered_board:
            print(" ".join(f"{cell:2}" for cell in row))
        
        print("Path:", self.path)