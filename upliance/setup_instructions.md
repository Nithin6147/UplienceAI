# Setup Instructions

## For Full ADK Version (game_referee.py)

1. Get a Google AI API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

2. Set the environment variable:
```bash
# Windows
set GOOGLE_AI_API_KEY=your_api_key_here

# Or add to your system environment variables
```

3. Run the full version:
```bash
python game_referee.py
```

## For Demo Version (demo_game.py)

No API key required - run directly:
```bash
python demo_game.py
```

## Testing

Run the test suite:
```bash
python test_game.py
```

## Game Commands

- **Valid moves**: rock, paper, scissors, bomb
- **Shortcuts**: r, p, s, b
- **Aliases**: stone (rock), scissor (scissors)
- **Exit**: quit, exit, or Ctrl+C

## Example Game Session

```
🎮 Welcome to Rock-Paper-Scissors-Plus!
🎮 ROCK-PAPER-SCISSORS-PLUS RULES:
• Best of 3 rounds: rock beats scissors, paper beats rock, scissors beats paper
• Special move: BOMB beats everything (except bomb vs bomb = draw)
• Each player can use bomb only ONCE per game
• Invalid moves waste your round
• Game ends automatically after 3 rounds

Round 1/3 | Score: You 0 - 0 Bot | Available: Your 💣, Bot 💣
🎮 Round 1 - Your move? (💣 bomb available)
> rock

🎯 Round 1:
👤 You: rock
🤖 Bot: scissors
🎉 You win this round!
📊 Score: You 1 - 0 Bot

🎮 Round 2 - Your move? (💣 bomb available)
> bomb

🎯 Round 2:
👤 You: bomb
🤖 Bot: paper
🎉 You win this round!
📊 Score: You 2 - 0 Bot

🎮 Round 3 - Your move?
> paper

🎯 Round 3:
👤 You: paper
🤖 Bot: scissors
🤖 Bot wins this round!
📊 Score: You 2 - 1 Bot

========================================
🏁 GAME OVER!
📊 Final Score: You 2 - 1 Bot
🎉 YOU WIN THE GAME! 🎉
========================================
```