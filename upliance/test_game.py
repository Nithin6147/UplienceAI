"""
Simple test script to verify game logic without requiring API key
"""

from game_referee import GameState, GameLogic


def test_game_logic():
    """Test core game logic functions"""
    print("🧪 Testing Game Logic...")
    
    # Test move normalization
    assert GameLogic.normalize_move("rock") == "rock"
    assert GameLogic.normalize_move("R") == "rock"
    assert GameLogic.normalize_move("stone") == "rock"
    assert GameLogic.normalize_move("invalid") is None
    print("✅ Move normalization works")
    
    # Test winner determination
    assert GameLogic.determine_winner("rock", "scissors") == "user"
    assert GameLogic.determine_winner("paper", "rock") == "user"
    assert GameLogic.determine_winner("scissors", "paper") == "user"
    assert GameLogic.determine_winner("rock", "rock") == "draw"
    assert GameLogic.determine_winner("bomb", "rock") == "user"
    assert GameLogic.determine_winner("rock", "bomb") == "bot"
    assert GameLogic.determine_winner("bomb", "bomb") == "draw"
    print("✅ Winner determination works")
    
    # Test game state
    state = GameState()
    assert state.round_number == 1
    assert state.user_score == 0
    assert state.bot_score == 0
    assert not state.user_bomb_used
    assert not state.game_over
    print("✅ Game state initialization works")
    
    print("🎉 All tests passed!")


def simulate_game():
    """Simulate a game without ADK"""
    print("\n🎮 Simulating a game...")
    
    state = GameState()
    moves = [
        ("rock", "scissors"),  # User wins
        ("paper", "bomb"),     # Bot wins (bot uses bomb)
        ("bomb", "rock")       # User wins (user uses bomb)
    ]
    
    for i, (user_move, bot_move) in enumerate(moves, 1):
        print(f"\nRound {i}:")
        print(f"User: {user_move}, Bot: {bot_move}")
        
        winner = GameLogic.determine_winner(user_move, bot_move)
        print(f"Winner: {winner}")
        
        # Update state manually
        if winner == "user":
            state.user_score += 1
        elif winner == "bot":
            state.bot_score += 1
        
        if user_move == "bomb":
            state.user_bomb_used = True
        if bot_move == "bomb":
            state.bot_bomb_used = True
        
        state.round_number += 1
        
        print(f"Score: User {state.user_score} - {state.bot_score} Bot")
    
    state.game_over = True
    print(f"\n🏁 Final Score: User {state.user_score} - {state.bot_score} Bot")
    
    if state.user_score > state.bot_score:
        print("🎉 User wins!")
    elif state.bot_score > state.user_score:
        print("🤖 Bot wins!")
    else:
        print("🤝 It's a draw!")


if __name__ == "__main__":
    test_game_logic()
    simulate_game()