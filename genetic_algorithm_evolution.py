import random
import time
from utils import is_valid_tour


def select_parent(population, k=4):
    return max(random.sample(population, min(k, len(population))), key=len)


def evolve(
    n,
    build_tour_fn,
    crossover_fn,
    mutate_fn,
    start=(0,0),
    population_size=60,
    generations=250,
    crossover_rate=0.85,
    mutation_rate=0.25,
    elitism=4,
    local_search_fn=None,
    cancelled=lambda: False,
    on_generation=None,
):
    if n <= 0:
        raise ValueError("Board size must be positive")

    if population_size < 1:
        raise ValueError("Population size must be positive")

    if generations < 0:
        raise ValueError("Generations cannot be negative")

    if not 0 <= crossover_rate <= 1:
        raise ValueError("Crossover rate must be between 0 and 1")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1")

    if elitism < 1:
        raise ValueError("Elitism must be at least 1")

    if not (0 <= start[0] < n and 0 <= start[1] < n):
        raise ValueError("Invalid starting position")
    
    start_time = time.perf_counter()
    population = []
    for _ in range(population_size):
        if cancelled():
            break
        population.append(build_tour_fn(n, start, cancelled=cancelled))
    history = []
    if not population:
        return {
            "best_tour": [],
            "generations": 0,
            "elapsed_time": time.perf_counter() - start_time,
            "history": [],
            "success": False,
            "stopped": True,}
    best = max(population, key=len)[:]

    for gen in range(1, generations + 1):
        if cancelled():
            break

        population.sort(key=len, reverse=True)
        if len(population[0]) > len(best):
            best = population[0][:]

        history.append({"gen": gen, "best_len": len(best)})
        if on_generation:
            on_generation(gen, best[:], len(best))

        if len(best) == n * n and is_valid_tour(best, n):
            break

        elite_count = min(population_size, max(1, elitism))
        next_pop = [ind[:] for ind in population[: elite_count]]
        while len(next_pop) < population_size:
            if cancelled():
                break
            p1, p2 = select_parent(population), select_parent(population)
            child = (crossover_fn(p1, p2, n, start, cancelled=cancelled) if random.random() < crossover_rate else p1[:])
            if cancelled():
                break
            if random.random() < mutation_rate:
                child = mutate_fn(child, n, start, cancelled)
                if cancelled():
                    break
            if local_search_fn:
                child = local_search_fn(child, n)
                if cancelled():
                    break
                next_pop.append(child)
        population = next_pop
        if cancelled():
            break

    return {
        "best_tour": best,
        "generations": len(history),
        "elapsed_time": time.perf_counter() - start_time,
        "history": history,
        "success": len(best) == n * n and is_valid_tour(best, n),
        "stopped": cancelled()
    }