import random
import math


class City:
    def __init__(self, x, y, index):
        self.x = x
        self.y = y
        self.index = index

    def distance_to(self, other):
        dx = self.x - other.x
        dy = self.y - other.y
        return math.sqrt(dx * dx + dy * dy)


def generate_cities(num_cities):
    cities = []
    for i in range(num_cities):
        x = random.uniform(0, 100)
        y = random.uniform(0, 100)
        cities.append(City(x, y, i))
    return cities

class AntColony:
    def __init__(self, cities, num_ants=20, alpha=1.0, beta=2.0, evaporation_rate=0.5, Q=100, iterations=100):
        self.cities = cities
        self.num_cities = len(cities)
        self.num_ants = num_ants
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.Q = Q
        self.iterations = iterations

        self.dist_matrix = [[0.0] * self.num_cities for _ in range(self.num_cities)]
        for i in range(self.num_cities):
            for j in range(self.num_cities):
                if i != j:
                    self.dist_matrix[i][j] = cities[i].distance_to(cities[j])
                else:
                    self.dist_matrix[i][j] = float('inf')

        self.pheromone = [[1.0] * self.num_cities for _ in range(self.num_cities)]
        self.best_path = None
        self.best_length = float('inf')

    def _calculate_path_length(self, path):
        total = 0.0
        for i in range(self.num_cities - 1):
            total += self.dist_matrix[path[i]][path[i + 1]]
        total += self.dist_matrix[path[-1]][path[0]]
        return total

    def _select_next_city(self, current, visited):
        unvisited = []
        pheromone_values = []
        heuristic_values = []

        for city_idx in range(self.num_cities):
            if city_idx not in visited:
                unvisited.append(city_idx)
                pheromone_values.append(self.pheromone[current][city_idx] ** self.alpha)
                heuristic_values.append((1.0 / self.dist_matrix[current][city_idx]) ** self.beta)

        if not unvisited:
            return None

        probabilities = [p * h for p, h in zip(pheromone_values, heuristic_values)]
        total = sum(probabilities)

        if total == 0:
            return random.choice(unvisited)

        probabilities = [p / total for p in probabilities]
        rand = random.random()
        cum_sum = 0.0

        for idx, prob in enumerate(probabilities):
            cum_sum += prob
            if rand <= cum_sum:
                return unvisited[idx]

        return unvisited[-1]

    def _construct_solution(self):
        start_city = random.randint(0, self.num_cities - 1)
        visited = [start_city]
        current = start_city

        while len(visited) < self.num_cities:
            next_city = self._select_next_city(current, visited)
            if next_city is None:
                break
            visited.append(next_city)
            current = next_city

        return visited

    def _update_pheromones(self, all_paths, all_lengths):
        for i in range(self.num_cities):
            for j in range(self.num_cities):
                self.pheromone[i][j] *= (1.0 - self.evaporation_rate)

        for path, length in zip(all_paths, all_lengths):
            delta = self.Q / length
            for i in range(self.num_cities - 1):
                a, b = path[i], path[i + 1]
                self.pheromone[a][b] += delta
                self.pheromone[b][a] += delta
            a, b = path[-1], path[0]
            self.pheromone[a][b] += delta
            self.pheromone[b][a] += delta

    def solve(self, verbose=True):
        for iteration in range(self.iterations):
            all_paths = []
            all_lengths = []

            for _ in range(self.num_ants):
                path = self._construct_solution()
                length = self._calculate_path_length(path)
                all_paths.append(path)
                all_lengths.append(length)

                if length < self.best_length:
                    self.best_length = length
                    self.best_path = path.copy()

            self._update_pheromones(all_paths, all_lengths)

            if verbose and (iteration % 20 == 0 or iteration == self.iterations - 1):
                print(f"Итерация {iteration + 1}/{self.iterations}, лучшая длина = {self.best_length:.2f}")

        return self.best_path, self.best_length


cities = generate_cities(10)
print("Список городов:")
for city in cities:
    print(f"  Город {city.index}: ({city.x:.2f}, {city.y:.2f})")
print()
colony = AntColony(
    cities=cities,
    num_ants=15,
    alpha=1.0,
    beta=2.0,
    evaporation_rate=0.5,
    Q=100,
    iterations=100
)

best_path, best_length = colony.solve()
print(f"\nЛучшая длина маршрута: {best_length:.2f}")
print("Маршрут:", " -> ".join([str(i) for i in best_path]) + f" -> {best_path[0]}")