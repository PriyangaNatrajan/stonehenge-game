from flask import Flask, request, jsonify
from flask_cors import CORS

from stonehenge import StonehengeState
from strategy import (
    interactive_strategy,
    rough_outcome_strategy,
    recursive_minimax_strategy,
    iterative_minimax_strategy
)

app = Flask(__name__)
CORS(app)

# Store game states in memory
ACTIVE_GAMES = {}

STRATEGIES = {
    "interactive_strategy": interactive_strategy,
    "rough_outcome_strategy": rough_outcome_strategy,
    "recursive_minimax_strategy": recursive_minimax_strategy,
    "iterative_minimax_strategy": iterative_minimax_strategy
}


# ---------------------------------------------------------
# NEW GAME
# ---------------------------------------------------------
@app.get("/api/stonehenge/new")
def new_game():
    try:
        side = int(request.args.get("side", 1))
    except:
        return jsonify({"error": "Invalid side length"}), 400

    # FIX: Must pass (is_p1_turn=True, side_length)
    state = StonehengeState(True, side)
    ACTIVE_GAMES[side] = state

    return jsonify(serialize_state(state))


# ---------------------------------------------------------
# MAKE MOVE
# ---------------------------------------------------------
@app.post("/api/stonehenge/move")
def play_move():
    data = request.get_json(force=True)
    side = data.get("side")
    move = data.get("move")
    aiStrategy = data.get("aiStrategy")

    # If game doesn't exist yet, create it
    if side not in ACTIVE_GAMES:
        ACTIVE_GAMES[side] = StonehengeState(True, side)

    state = ACTIVE_GAMES[side]

    # AI move
    if aiStrategy:
        if aiStrategy not in STRATEGIES:
            return jsonify({"error": "Unknown strategy"}), 400

        strat_fn = STRATEGIES[aiStrategy]
        move = strat_fn(state)

    # Apply move
    try:
        state = state.make_move(move)
    except Exception as e:
        return jsonify({"error": f"Invalid move: {str(e)}"}), 400

    ACTIVE_GAMES[side] = state

    # Game finished?
    if state.is_game_over():
        return jsonify({
            **serialize_state(state),
            "status": f"Game Over — Winner: {state.get_current_player_name()}"
        })

    return jsonify({
        **serialize_state(state),
        "status": f"Turn: {state.get_current_player_name()}"
    })


# ---------------------------------------------------------
# SERIALIZER
# ---------------------------------------------------------
def serialize_state(state: StonehengeState):
    return {
        "possible_moves": state.get_possible_moves(),
        "turn": state.get_current_player_name(),
        "gameboard": str(state),
        "status": "OK"
    }


# ---------------------------------------------------------
# RUN SERVER
# ---------------------------------------------------------
if __name__ == "__main__":
    print("🔥 Stonehenge server running on http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
