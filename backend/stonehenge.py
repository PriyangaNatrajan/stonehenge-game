from game_state import GameState

def modify_board(gameboard, ley_lines, move, player_num):

    for key in gameboard:
        line = gameboard[key]
        for i, c in enumerate(line):
            if c == move:
                line[i] = player_num

    for key, line in gameboard.items():
        owned = sum(1 for c in line if c == player_num)
        total = len(line)
        if owned >= total / 2 and ley_lines[key] == '@':
            ley_lines[key] = player_num

class StonehengeState(GameState):
    def __init__(self, is_p1_turn: bool, side_length: int,
                 gameboard=None, ley_lines=None):

        GameState.__init__(self, is_p1_turn)

        self.side_length = int(side_length)
        if gameboard is None:
            self.gameboard = self._initial_board(self.side_length)
        else:
            self.gameboard = gameboard
        if ley_lines is None:
            self.ley_lines = {k: '@' for k in self.gameboard}
        else:
            self.ley_lines = ley_lines
    def _initial_board(self, n):
        if n == 1:
            return {1: ['A'], 2: ['B', 'C'], 3: ['B'], 4: ['A', 'C'],
                    5: ['C'], 6: ['A', 'B']}
        if n == 2:
            return {1: ['A', 'C'], 2: ['B', 'D', 'F'], 3: ['E', 'G'],
                    4: ['B', 'E'], 5: ['A', 'D', 'G'], 6: ['C', 'F'],
                    7: ['F', 'G'], 8: ['C', 'D', 'E'], 9: ['A', 'B']}
        if n == 3:
            return {1: ['A', 'C', 'F'], 2: ['B', 'D', 'G', 'J'],
                    3: ['E', 'H', 'K'], 4: ['I', 'L'],
                    5: ['B', 'E', 'I'], 6: ['A', 'D', 'H', 'L'],
                    7: ['C', 'G', 'K'], 8: ['F', 'J'],
                    9: ['J', 'K', 'L'], 10: ['F', 'G', 'H', 'I'],
                    11: ['C', 'D', 'E'], 12: ['A', 'B']}
        if n == 4:
            return {1: ['A', 'C', 'F', 'J'], 2: ['B', 'D', 'G', 'K', 'O'],
                    3: ['E', 'H', 'L', 'P'], 4: ['T', 'M', 'Q'],
                    5: ['N', 'R'], 6: ['B', 'E', 'T', 'N'],
                    7: ['A', 'D', 'H', 'M', 'R'], 8: ['C', 'G', 'L', 'Q'],
                    9: ['F', 'K', 'P'], 10: ['J', 'O'],
                    11: ['O', 'P', 'Q', 'R'],
                    12: ['J', 'K', 'L', 'M', 'N'],
                    13: ['F', 'G', 'H', 'I'], 14: ['C', 'D', 'E'],
                    15: ['A', 'B']}
        if n == 5:
            return {1: ['A', 'C', 'F', 'J', 'O'],
                    2: ['B', 'D', 'G', 'K', 'P', 'U'],
                    3: ['E', 'H', 'L', 'Q', 'V'],
                    4: ['I', 'M', 'R', 'W'], 5: ['N', 'S', 'X'],
                    6: ['T', 'Y'], 7: ['B', 'E', 'I', 'N', 'T'],
                    8: ['A', 'D', 'H', 'M', 'S', 'Y'],
                    9: ['C', 'G', 'L', 'R', 'X'],
                    10: ['F', 'K', 'Q', 'W'], 11: ['J', 'P', 'V'],
                    12: ['O', 'U'], 13: ['U', 'V', 'W', 'X', 'Y'],
                    14: ['O', 'P', 'Q', 'R', 'S', 'T'],
                    15: ['J', 'K', 'L', 'M', 'N'],
                    16: ['F', 'G', 'H', 'I'], 17: ['C', 'D', 'E'],
                    18: ['A', 'B']}
        raise ValueError("Side length must be 1–5.")
    def get_possible_moves(self):
        p1 = sum(1 for v in self.ley_lines.values() if v == 1)
        p2 = sum(1 for v in self.ley_lines.values() if v == 2)
        if p1 >= len(self.ley_lines) / 2 or p2 >= len(self.ley_lines) / 2:
            return []
        moves = []
        for line in self.gameboard.values():
            for c in line:
                if isinstance(c, str) and c.isalpha() and c not in moves:
                    moves.append(c)

        return sorted(moves)
    def make_move(self, move):
        new_board = {k: v[:] for k, v in self.gameboard.items()}
        new_ll = dict(self.ley_lines)
        player_num = 1 if self.p1_turn else 2
        modify_board(new_board, new_ll, move, player_num)
        next_turn = not self.p1_turn
        return StonehengeState(
            next_turn,
            self.side_length,
            new_board,
            new_ll
        )
    def is_game_over(self):
        p1 = sum(1 for v in self.ley_lines.values() if v == 1)
        p2 = sum(1 for v in self.ley_lines.values() if v == 2)
        return p1 >= len(self.ley_lines) / 2 or p2 >= len(self.ley_lines) / 2
    def get_current_player_name(self):
        return "p1" if self.p1_turn else "p2"
    @property
    def current_state(self):
        return self
    def rough_outcome(self):
        if self.is_game_over():
            return -1
        p1 = sum(1 for v in self.ley_lines.values() if v == 1)
        p2 = sum(1 for v in self.ley_lines.values() if v == 2)
        half = len(self.ley_lines) / 2
        if self.p1_turn and p1 >= half:
            return 1
        if not self.p1_turn and p2 >= half:
            return 1
        if self.p1_turn and p2 >= half:
            return -1
        if not self.p1_turn and p1 >= half:
            return -1
        return 0
    def __str__(self):
        lines = [f"Turn: {'P1' if self.p1_turn else 'P2'}"]
        lines.append(f"Ley-lines: {self.ley_lines}")
        lines.append("Board:")
        for k in sorted(self.gameboard):
            lines.append(f"{k}: {self.gameboard[k]}")
        return "\n".join(lines)
