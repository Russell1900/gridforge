class TestMain:
    def test_module_imports(self):
        """Main module should be importable without errors."""
        import main  # noqa

    def test_main_function_exists(self):
        import main

        assert callable(main.main)

    def test_game_created_in_main(self):
        import main

        # Just verify the import works and doesn't crash at module level
        assert hasattr(main, "main")
