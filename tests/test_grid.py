import pytest


class TestGrid:
    @pytest.fixture
    def grid(self):
        from core.grid import Grid

        return Grid(width=10, height=10, entry=(0, 4), exit_pos=(9, 5))

    def test_create_with_correct_dimensions(self, grid):
        assert grid.width == 10
        assert grid.height == 10
        assert grid.entry == (0, 4)
        assert grid.exit_pos == (9, 5)

    def test_initial_grid_all_empty(self, grid):
        for col in range(grid.width):
            for row in range(grid.height):
                assert grid.get_cell(col, row) == 0

    def test_place_tower_marks_blocked(self, grid):
        grid.place_tower((3, 3))
        assert grid.get_cell(3, 3) == 1

    def test_place_tower_duplicate_raises(self, grid):
        grid.place_tower((3, 3))
        with pytest.raises(ValueError):
            grid.place_tower((3, 3))

    def test_remove_tower_restores_empty(self, grid):
        grid.place_tower((3, 3))
        grid.remove_tower((3, 3))
        assert grid.get_cell(3, 3) == 0

    def test_remove_tower_not_present_raises(self, grid):
        with pytest.raises(ValueError):
            grid.remove_tower((5, 5))

    def test_find_path_empty_grid(self, grid):
        path = grid.find_path()
        assert path is not None
        assert path[0] == (0, 4)
        assert path[-1] == (9, 5)

    def test_find_path_detours_around_obstacles(self, grid):
        # Block most direct path
        grid.place_tower((1, 4))
        grid.place_tower((2, 4))
        path = grid.find_path()
        assert path is not None
        # Path should not contain blocked cells
        for pos in path:
            assert pos != (1, 4)
            assert pos != (2, 4)

    def test_find_path_returns_none_when_fully_blocked(self, grid):
        # Block all cells around entry
        grid.place_tower((0, 3))
        grid.place_tower((0, 5))
        grid.place_tower((1, 3))
        grid.place_tower((1, 4))
        grid.place_tower((1, 5))
        # Actually let's just build a wall that's easier to reason about
        # Remove those and try a vertical wall blocking exit
        grid2 = type(grid)(width=3, height=3, entry=(0, 1), exit_pos=(2, 1))
        grid2.place_tower((1, 0))
        grid2.place_tower((1, 1))
        grid2.place_tower((1, 2))
        path = grid2.find_path()
        assert path is None

    def test_is_path_available(self, grid):
        assert grid.is_path_available() is True
        # Block exit column
        for row in range(10):
            grid.place_tower((1, row))
        assert grid.is_path_available() is False

    def test_grid_distance(self, grid):
        d = grid.grid_distance((0, 0), (3, 4))
        assert d == pytest.approx(5.0)  # Euclidean: sqrt(9 + 16)

    def test_grid_distance_manhattan(self, grid):
        d = grid.grid_distance((0, 0), (3, 4), method="manhattan")
        assert d == 7

    def test_find_blocking_towers_returns_blocking_positions(self, grid):
        grid.place_tower((1, 0))
        grid.place_tower((1, 1))
        grid.place_tower((1, 2))
        grid.place_tower((1, 3))
        grid.place_tower((1, 4))
        grid.place_tower((1, 5))
        grid.place_tower((1, 6))
        grid.place_tower((1, 7))
        grid.place_tower((1, 8))
        grid.place_tower((1, 9))
        blockers = grid.find_blocking_towers()
        assert len(blockers) > 0

    def test_path_cache_reused_when_no_change(self, grid):
        path1 = grid.find_path()
        path2 = grid.find_path()
        # Same list object (cached)
        assert path1 is path2

    def test_path_cache_invalidated_on_tower_change(self, grid):
        path1 = grid.find_path()
        grid.place_tower((3, 3))
        path2 = grid.find_path()
        assert path1 is not path2

    def test_clear_tower_resets_cache(self, grid):
        grid.place_tower((3, 3))
        path1 = grid.find_path()
        grid.remove_tower((3, 3))
        path2 = grid.find_path()
        assert path1 is not path2
