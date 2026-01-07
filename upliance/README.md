# AI Game Referee - Rock-Paper-Scissors-Plus

A minimal AI chatbot that referees a best-of-3 Rock-Paper-Scissors-Plus game using Google ADK.

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your Google AI API key:
```bash
export GOOGLE_AI_API_KEY="your_api_key_here"
```

3. Run the game:
```bash
python game_referee.py
```

## Game Rules

- Best of 3 rounds
- Valid moves: rock, paper, scissors, bomb
- Bomb beats all moves (except bomb vs bomb = draw)
- Each player can use bomb only once per game
- Invalid input wastes the round
- Game ends automatically after 3 rounds

## Architecture

### State Model
The `GameState` dataclass tracks all game information:
- Round number and scores
- Bomb usage flags for both players
- Complete rounds history
- Game over status

State persists across turns and is serializable to JSON for potential persistence.

### Agent/Tool Design

**Three-layer separation:**

1. **Intent Understanding** (`validate_move` tool)
   - Normalizes user input using aliases (r→rock, b→bomb)
   - Validates move legality (bomb usage, valid moves)
   - Uses ADK tool for structured validation

2. **Game Logic** (`GameLogic` class)
   - Pure functions for winner determination
   - Bot move selection strategy
   - No state mutation - only logic

3. **Response Generation** (`GameReferee` class)
   - Orchestrates game flow
   - Uses `update_game_state` ADK tool for state mutations
   - Generates user-friendly responses

### ADK Usage

**Tools Implemented:**
- `validate_move`: Structured input validation with fallback
- `update_game_state`: State mutation tracking with ADK integration

**ADK Features Used:**
- Function declarations with typed schemas
- Tool configuration and calling modes
- Structured outputs for validation results
- Fallback handling for API failures

### Bot Strategy
- Random moves for rounds 1-2
- Strategic bomb usage in round 3 if behind
- Defensive play when ahead

## Tradeoffs Made

1. **Simplicity over Polish**: Focused on core logic rather than UX refinements
2. **Fallback Handling**: ADK calls have manual fallbacks to ensure reliability
3. **State in Memory**: No persistence - game state resets on restart
4. **Basic Bot AI**: Simple strategy rather than complex ML

## Future Improvements

With more time, I would add:

1. **Enhanced Bot AI**: Learning from user patterns, difficulty levels
2. **State Persistence**: Save/load games using JSON files
3. **Better UX**: Colored output, move history display, undo functionality
4. **Advanced ADK**: More sophisticated tool chaining and structured outputs
5. **Testing**: Unit tests for game logic and integration tests
6. **Multiple Game Modes**: Tournament mode, custom rules

## Technical Notes

- Uses Google ADK for structured tool calling
- Dataclass-based state management for type safety
- Clean separation of concerns (logic/state/presentation)
- Graceful error handling with fallbacks
- CLI interface for easy testing

The solution prioritizes correctness, clear architecture, and proper ADK integration over advanced features.