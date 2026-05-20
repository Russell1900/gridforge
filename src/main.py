from engine.game import Game


def main():
    data_dir = "src/data"
    game = Game(data_dir)
    game.run()


if __name__ == "__main__":
    main()
