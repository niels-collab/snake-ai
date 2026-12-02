import torch
from torch import nn

class SnakeModel(nn.Module):
    def __init__(self):
        super().__init__()

        self.hidden = nn.Linear(12, 32)
        self.activation = nn.ReLU()
        self.output = nn.Linear(32, 4)
    def forward(self, state):
        x = self.hidden(state)
        x = self.activation(x)
        return self.output(x)