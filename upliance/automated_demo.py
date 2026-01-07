"""
Automated demo to show the game working
"""

from demo_game import DemoGameReferee


def run_automated_demo():
    """Run an automated demo game"""
    referee = DemoGameReferee()
    
    print("🎮 AUTOMATED DEMO - Rock-Paper-Scissors-Plus")
    print("=" * 50)
    print(referee.explain_rules())
    print(f"\n{referee.get_status()}")
    
    # Simulate a game with predefined moves
    moves = ["rock", "invalid_move", "bomb"]
    
    for i, move in enumerate(moves, 1):
        print(f"\n{'='*20} ROUND {i} {'='*20}")
        print(f"🎮 User input: '{move}'")
        print("-" * 50)
        
        result = referee.play_round(move)
        print(result)
        
        if referee.state.game_over:
            break
    
    print("\n" + "="*50)
    print("🎯 DEMO COMPLETE!")
    print("Game state tracked correctly:")
    print(f"- Rounds played: {len(referee.state.rounds_history)}")
    print(f"- User bomb used: {referee.state.user_bomb_used}")
    print(f"- Bot bomb used: {referee.state.bot_bomb_used}")
    print(f"- Game over: {referee.state.game_over}")


if __name__ == "__main__":
    run_automated_demo()