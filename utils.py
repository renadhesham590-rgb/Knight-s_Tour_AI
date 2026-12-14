
from board import KnightBoard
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

def is_valid_tour(path, n):
    """Checks if a path is a valid knight's tour."""
    if len(path) != n * n:
        return False
    
    if len(set(path)) != n * n:
        return False
    
    for row, col in path:
        if not (0 <= row < n and 0 <= col < n):
            return False
    
    for i in range(len(path) - 1):
        row1, col1 = path[i]
        row2, col2 = path[i + 1]
        if not is_valid_move(row1, col1, row2, col2):
            return False
    return True