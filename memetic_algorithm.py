import random

from genetic_algorithm import build_random_tour, crossover, mutate, grow_path
from genetic_algorithm_evolution import evolve
from utils import is_valid_tour


def local_search(path, n, trials=3, cancelled=lambda: False):
    best_path = path[:]
    if len(best_path) <= 1:
        return best_path
    if len(best_path) == n * n and is_valid_tour(best_path, n):
        return best_path

    possible_cuts = list(range(1, len(best_path)))
    number_of_trials = min(trials, len(possible_cuts))
    selected_cuts = random.sample(possible_cuts, number_of_trials)

    for cut in selected_cuts:
        if cancelled():
            break
        prefix = best_path[:cut]
        candidate = grow_path(prefix, n, cancelled=cancelled)
        if len(candidate) > len(best_path):
            best_path = candidate
        if len(best_path) == n * n and is_valid_tour(best_path, n):
            break

    return best_path


def memetic_algorithm(
    n,  # n --> number of squares
    start=(0,0),
    population_size=60,
    generations=250, # maximum number of generations
    crossover_rate=0.85,
    mutation_rate=0.25,
    elitism=4,  # best paths kept for the next generation
    local_search_trials=3,
    cancelled=lambda: False,
    on_generation=None,
):
    if n < 1:
        raise ValueError("Board size must be positive")
    if not (0 <= start[0] < n and 0 <= start[1] < n):
        raise ValueError("Invalid starting position")
    if population_size < 1:
        raise ValueError("Population size must be positive")
    if generations < 0:
        raise ValueError("Generations cannot be negative")
    if not (0 <= crossover_rate <= 1):
        raise ValueError("Crossover rate must be between 0 and 1")
    if not (0 <= mutation_rate <= 1):
        raise ValueError("Mutation rate must be between 0 and 1")
    if local_search_trials < 0:
        raise ValueError("Local search trials cannot be negative")
    if elitism < 1:
        raise ValueError("Elitism must be at least 1")
    if n == 1:
        return {
            "algorithm": "Memetic Algorithm",
            "success": True,
            "path": [start],
            "execution_time": 0,
            "board_size": n,
            "iterations": 0,
            "generations": 0,
            "history": [],
            "stopped": False,
        }

    result = evolve(
        n=n,
        build_tour_fn=build_random_tour,
        crossover_fn=crossover,
        mutate_fn=mutate,
        start=start,
        population_size=population_size,
        generations=generations,
        crossover_rate=crossover_rate,
        mutation_rate=mutation_rate,
        elitism=min(max(1, elitism), population_size),
        local_search_fn=lambda path, size, stop_check: local_search(
            path,
            size,
            trials=local_search_trials,
            cancelled=stop_check
        ),
        cancelled=cancelled,
        on_generation=on_generation
    )
    result["algorithm"] = "Memetic Algorithm"
    result["path"] = result.pop("best_tour")
    result["execution_time"] = result.pop("elapsed_time")
    result["board_size"] = n
    result["iterations"] = result["generations"]
    result["success"] = (len(result["path"]) == n * n and is_valid_tour(result["path"], n))
    return result


if __name__ == "__main__":
    out = memetic_algorithm(5)
    print("Success:", out["success"], "Length:", len(out["path"]))