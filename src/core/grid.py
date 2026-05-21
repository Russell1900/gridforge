import heapq
import math
from collections import deque
from constants import EMPTY, BLOCKED

_CARDINAL_DIRS = [(0, -1), (0, 1), (-1, 0), (1, 0)]


class Grid:
    def __init__(self, width, height, entry, exit_pos):
        self.width = width
        self.height = height
        self.entry = tuple(entry)
        self.exit_pos = tuple(exit_pos)
        self._cells = [[EMPTY for _ in range(height)] for _ in range(width)]
        self._path_cache = None

    def get_cell(self, col, row):
        return self._cells[col][row]

    def place_tower(self, pos):
        col, row = pos
        if self._cells[col][row] == BLOCKED:
            raise ValueError(f"Cell ({col}, {row}) is already blocked")
        self._cells[col][row] = BLOCKED
        self._invalidate_cache()

    def remove_tower(self, pos):
        col, row = pos
        if self._cells[col][row] != BLOCKED:
            raise ValueError(f"No tower at ({col}, {row})")
        self._cells[col][row] = EMPTY
        self._invalidate_cache()

    def _invalidate_cache(self):
        self._path_cache = None

    def _in_bounds(self, col, row):
        return 0 <= col < self.width and 0 <= row < self.height

    def _is_passable(self, col, row):
        if (col, row) == self.entry or (col, row) == self.exit_pos:
            return True
        return self._cells[col][row] == EMPTY

    def find_path(self):
        if self._path_cache is not None:
            return self._path_cache

        start = self.entry
        goal = self.exit_pos

        open_set = []
        heapq.heappush(open_set, (0, id(start), start))
        came_from = {}
        g_score = {start: 0}

        while open_set:
            _, _, current = heapq.heappop(open_set)

            if current == goal:
                path = self._reconstruct_path(came_from, current)
                self._path_cache = path
                return path

            for neighbor in self._neighbors(current):
                tentative_g = g_score[current] + 1
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self._heuristic(neighbor, goal)
                    heapq.heappush(open_set, (f_score, id(neighbor), neighbor))
                    came_from[neighbor] = current

        self._path_cache = None
        return None

    def _reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def _neighbors(self, pos):
        col, row = pos
        result = []
        for dc, dr in _CARDINAL_DIRS:
            nc, nr = col + dc, row + dr
            if self._in_bounds(nc, nr) and self._is_passable(nc, nr):
                result.append((nc, nr))
        return result

    def _heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def is_path_available(self):
        return self.find_path() is not None

    def grid_distance(self, pos_a, pos_b, method="euclidean"):
        dx = pos_a[0] - pos_b[0]
        dy = pos_a[1] - pos_b[1]
        if method == "manhattan":
            return abs(dx) + abs(dy)
        return math.sqrt(dx * dx + dy * dy)

    def grid_distance_sq(self, pos_a, pos_b):
        dx = pos_a[0] - pos_b[0]
        dy = pos_a[1] - pos_b[1]
        return dx * dx + dy * dy

    def find_blocking_towers(self):
        """Return list of blocked positions that, if removed, might open a path."""
        # BFS from entry to find reachable cells
        reachable = self._bfs_reachable(self.entry)
        # Blocking towers are BLOCKED cells adjacent to reachable area
        blockers = set()
        for col, row in reachable:
            for dc, dr in _CARDINAL_DIRS:
                nc, nr = col + dc, row + dr
                if self._in_bounds(nc, nr) and self._cells[nc][nr] == BLOCKED:
                    blockers.add((nc, nr))
        return sorted(blockers)

    def _bfs_reachable(self, start):
        visited = {start}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in self._neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return visited
