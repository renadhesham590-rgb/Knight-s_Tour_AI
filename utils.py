#Contains shared rules and helper functions that other algorithms can call
#A knight moves in an "L" shape: two squares horizontally and one vertically or two vertically and one horizontally.
from board import KnightBoard #Utility functions use board class to check if a square is inside the board or has been visited.
KNIGHT_MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (2, -1), (1, -2), (-1, -2), (-2, -1)
]

def is_valid_move(row1, col1, row2, col2):
    """Checks if the move from (row1, col1) to (row2, col2) is a legal knight move."""
    row_difference = abs(row1 - row2)
    col_difference = abs(col1 - col2)
    return (
        (row_difference == 2 and col_difference == 1)
        or (row_difference == 1 and col_difference == 2)
    )
def get_valid_moves(board, row, col):
    """Returns legal, unvisited destinations for a knight from the current square."""
    valid_moves = []
    for row_change, col_change in KNIGHT_MOVES:
        new_row = row + row_change
        new_col = col + col_change
        if board.is_inside_board(new_row, new_col) and not board.is_visited(new_row, new_col):
            valid_moves.append((new_row, new_col))
    return valid_moves
#Used mostly by Genetic Algorithm and Memetic Algorithm to evaluate/verify a finished path. Checks uniquesness, bounds, legal jumps.
def is_valid_tour(path, n):
    """Checks if a path is a valid knight's tour."""
    if len(path) != n * n:
        return False
    #Check if all squares are visited exactly once
    if len(set(path)) != n * n:
        return False
    #Check if every coordinate is inside the board
    for row, col in path:
        if not (0 <= row < n and 0 <= col < n):
            return False
    #Every consecutive pair of coordinates must be a legal knight move
    for i in range(len(path) - 1):
        row1, col1 = path[i]
        row2, col2 = path[i + 1]
        if not is_valid_move(row1, col1, row2, col2):
            return False
    return True