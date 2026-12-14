from board import KnightBoard 
from utils import get_valid_moves
import time 
def solve_backtracking(board , row , col , stats, callback = None, cancelled = lambda : False):
    stats["calls"] += 1
    if cancelled():
        return False
    board.visit_square(row, col)

    #Save the best path found so far
    if len(board.path) > len(stats["best_path"]):
        stats["best_path"] = board.path.copy()

    event = {
        "type" : "visit",
        "position" : (row , col),
        "step" : len(board.path)
    }
    stats["events"].append(event)
    if callback:
        callback(event)
    if board.is_tour_complete():
        return True
    moves = get_valid_moves(board, row , col )
    for next_row , next_col in moves:
        if cancelled():
            break
        if solve_backtracking(board, next_row , next_col, stats,callback, cancelled):
            return True
    board.unvisit_square(row, col)
    event = {
    "type": "backtrack",
    "position": (row, col),
    "step": len(board.path)
    }
    stats["events"].append(event)
    if callback:
        callback(event)
    return False
 
def run_backtracking(n , start_row = 0 , start_col = 0 , callback = None, cancelled = lambda : False):

    if n <= 0:
        raise ValueError("Board size must be positive")

    board = KnightBoard(n)
    if not board.is_inside_board(start_row,start_col):
        return{
            "algorithm": "Backtracking",
            "success":False,
            "error":"Invalid starting point",
            "board" :board,
            "path":[],
            "execution_time":0,
            "iterations":0,
            "recursive_calls":0,
            "board_size":n,
            "events":[]
        }
    
    
    stats = {"calls" : 0,
             "events":[], "best_path":[]}
    start_time = time.perf_counter()
    success = solve_backtracking(
        board,
        start_row,
        start_col,
        stats,
        callback,
        cancelled
    )
    if not success:
        board.reset_board()
        for row, col in stats["best_path"]:
            board.visit_square(row, col)
    end_time = time.perf_counter()
    execution_time = end_time - start_time
    results = {
        "algorithm": "Backtracking",
        "success": success,
        "stopped": cancelled(),
        "board": board,
        "path": board.path.copy(),
        "execution_time": execution_time,
        "iterations": stats["calls"],
        "recursive_calls": stats["calls"],
        "board_size": n,
        "events": stats["events"]
    }
    return results

    

if __name__ == "__main__":
    print("knights tour ---- BackTracking Solver")
    n = int(input("pls enter board size"))
    start_row = int(input("pls enter starting row: "))
    start_col = int(input("pls enter starting column: "))
    results = run_backtracking(n, start_row, start_col)
    print("\n BACKTRACKING RESULTS")
    if results["success"]:
        print("solution found")
        results["board"].display_board()
    else:
        print("no solution found")
    print(f'execution time:{results["execution_time"]} seconds')
    print(f'recursive_calls:{results["recursive_calls"]}')