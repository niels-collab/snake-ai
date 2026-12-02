import snake, snake_ai_model, torch
model = None

DIRECTIONS = (
    (0, 1),   # Up
    (1, 0),   # Right
    (0, -1),  # Down
    (-1, 0),  # Left
)

def Setup():
    global model
    model = snake_ai_model.SnakeModel()
    print(model)
    snake.run_by_ai = True
    snake.DrawCheckerboard()
    
    snake.Load()

def GetState():
    body = snake.snake
    apple = snake.apple
    direction = snake.current_direction
    width = snake.BLOCK_WIDTH
    height = snake.BLOCK_HEIGHT
    if not body:
        raise RuntimeError("Initialize the snake before creating its state.")

    head_x, head_y = body[0]
    apple_x, apple_y = apple

    moving = [
        direction == move
        for move in DIRECTIONS
    ]

    # Your game uses positive Y for up.
    food = [
        apple_y > head_y,  # Apple above
        apple_x > head_x,  # Apple right
        apple_y < head_y,  # Apple below
        apple_x < head_x,  # Apple left
    ]

    def would_collide(dx, dy):
        x = head_x + dx
        y = head_y + dy

        return (
            x < 0
            or x >= width
            or y > 0
            or y < 1 - height
            or (x, y) in body
        )

    danger = [
        would_collide(dx, dy)
        for dx, dy in DIRECTIONS
    ]

    return torch.tensor(
        [moving + food + danger],
        dtype=torch.float32,
    )
    
def GetMove():
    key_directions = [
                    (0, 1),
                    (1, 0),
                    (0, -1),
                    (-1, 0)
    ]
    with torch.no_grad():
        scores = model(GetState())
        action = scores.argmax(dim=-1).item()
        return key_directions[action]
if __name__ == "__main__":
    Setup()