import torch, numpy, snake
def Setup():
    snake.run_by_ai = True
    snake.DrawCheckerboard()
    snake.Load()
def GetMove():
    key_directions = [
                    (0, 1),
                    (1, 0),
                    (0, -1),
                    (-1, 0)
    ]
    return key_directions[1], True # index the ai chooses and of it chooses a direction eg: False = Null
if __name__ == "__main__":
    Setup()