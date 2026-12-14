import random
import time

from board import KnightBoard
from utils import get_valid_moves, is_valid_tour

def choose_next(board, row, col, cancelled=lambda: False):
    if cancelled():
        return None
    # warnsdorff style: prefer squares with few onward moves, with some randomness
    options = get_valid_moves(board, row, col)
    if not options:
        return None

    random.shuffle(options)
    degrees = {p: len(get_valid_moves(board, p[0], p[1]))
               for p in options}
    best = min(degrees.values())
    return random.choice([p for p in options if degrees[p] <= best + 1])


def grow_path(prefix, n, cancelled=lambda: False):
    board = KnightBoard(n)

    for row, col in prefix:
        if cancelled():
            break
        board.visit_square(row, col)

    while not board.is_tour_complete():
        if cancelled():
            break

        row, col = board.path[-1]
        nxt = choose_next(board, row, col, cancelled)

        if nxt is None:
            break

        board.visit_square(nxt[0], nxt[1])

    return board.path[:]


def build_random_tour(n, start=(0,0), cancelled=lambda: False):
    return grow_path([start], n, cancelled)


def crossover(parent_a, parent_b, n, start=(0,0), cancelled=lambda: False):
    if cancelled():
        return parent_a[:]

    if len(parent_a) <= 1:
        return build_random_tour(n, start, cancelled)
    # prefix from a, then follow b's order where the move is legal
    cut = random.randint(1, len(parent_a) - 1)
    child = parent_a[:cut]
    visited = set(child)

    for square in parent_b:
        if cancelled():
            break

        dr = abs(square[0] - child[-1][0])
        dc = abs(square[1] - child[-1][1])

        if square not in visited and (dr, dc) in ((1, 2), (2, 1)):
            child.append(square)
            visited.add(square)

    return grow_path(child, n, cancelled)


def mutate(path, n, start=(0,0), cancelled=lambda: False):
    if cancelled():
        return path[:]

    if len(path) <= 2:
        return build_random_tour(n, start, cancelled)
    # drop a random tail and regrow it
    cut = random.randint(1, len(path) - 1)
    return grow_path(path[:cut], n, cancelled)



def genetic_algorithm(n, start=(0,0), population_size=60, generations=250,
                      mutation_rate=0.25, cancelled=lambda: False,
                      progress=lambda g, best: None):

    if n <= 0:
        raise ValueError("Board size must be positive")

    board = KnightBoard(n)

    if not board.is_inside_board(start[0], start[1]):
        raise ValueError("Invalid starting position")

    if population_size < 1:
        raise ValueError("Population size must be positive")

    if generations < 0:
        raise ValueError("Generations cannot be negative")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1")

    start_time = time.perf_counter()

    if n == 1:
        return {
            "algorithm": "Genetic Algorithm",
            "success": True,
            "path": [start],
            "execution_time": time.perf_counter() - start_time,
            "board_size": n,
            "iterations": 0,
            "stopped": False
        }

    # Create the initial population
    population = []

    for _ in range(population_size):
        if cancelled():
            break

        population.append(build_random_tour(n, start, cancelled))

    if not population:
        return {
            "algorithm": "Genetic Algorithm",
            "success": False,
            "path": [],
            "execution_time": time.perf_counter() - start_time,
            "board_size": n,
            "iterations": 0,
            "stopped": True
        }

    best = max(population, key=len)[:]
    completed_generations = 0

    for generation in range(1, generations + 1):

        if cancelled():
            break

        population.sort(key=len, reverse=True)

        if len(population[0]) > len(best):
            best = population[0][:]

        progress(generation, len(best))

        if len(best) == n * n and is_valid_tour(best, n):
            return {
                "algorithm": "Genetic Algorithm",
                "success": True,
                "path": best,
                "execution_time": time.perf_counter() - start_time,
                "board_size": n,
                "iterations": generation,
                "stopped": False
            }

        # Keep the top 10% of the population
        elite = min(population_size, max(1, population_size // 10))
        new_population = [p[:] for p in population[:elite]]

        def pick():
            return max(
                random.sample(population, min(4, len(population))),
                key=len
            )

        while len(new_population) < population_size:

            if cancelled():
                break

            child = crossover(pick(), pick(), n, start, cancelled)

            if cancelled():
                break

            if random.random() < mutation_rate:
                child = mutate(child, n, start, cancelled)

            if cancelled():
                break

            new_population.append(child)

        if cancelled():
            break

        population = new_population
        completed_generations = generation

    population.sort(key=len, reverse=True)

    if len(population[0]) > len(best):
        best = population[0][:]

    return {
        "algorithm": "Genetic Algorithm",
        "success": len(best) == n * n and is_valid_tour(best, n),
        "path": best,
        "execution_time": time.perf_counter() - start_time,
        "board_size": n,
        "iterations": completed_generations,
        "stopped": cancelled()
    }
