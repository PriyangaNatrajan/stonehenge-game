from typing import List, Union, Any

class GameTree:
    state: Any
    score: int
    move: Any
    children: Union[List["GameTree"], None]
    def __init__(self, state: Any = None,
                 score: int = None,
                 move: Any = None,
                 children: Union[List["GameTree"], None] = None) -> None:
        self.state = state
        self.children = children[:] if children is not None else []
        self.score = score
        self.move = move

