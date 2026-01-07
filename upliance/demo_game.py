"""
Demo version of the AI Game Referee without requiring Google ADK API key
This shows the game flow and logic working
"""

import random
from game_referee import GameState, GameLogic


class DemoGameReferee:
    """Demo version without ADK dependency"""
    
    def __init__(self):
        self.state = GameState()
    
    def explain_rules(self) -> str:
        """Explain game rules in ≤5 lines"""
        return """🎮 ROCK-PAPER-SCISSORS-PLUS RULES:
• Best of 3 rounds: rock beats scissors, paper beats rock, scissors beats paper
• Special move: BOMB beats everything (except bomb vs bomb = draw)
• Each player can use bomb only ONCE per game
• Invalid moves waste your round
• Game ends automatically after 3 rounds"""
    
    def validate_move(self, user_input: str) -> dict:
        """Validate user move"""
        normalized_move = GameLogic.normalize_move(user_input)
        
        if not normalized_move:
            return {"valid": False, "move": None, "reason": "Invalid move"}
        
        if normalized_move == 'bomb' and self.state.user_bomb_used:
            return {"valid": False, "move": None, "reason": "Bomb already used"}
        
        return {"valid": True, "move": normalized_move, "reason": "Valid move"}
    
    def update_game_state(self, user_move: str, bot_move: str, winner: str) -> None:
        """Update game state"""
        round_data = {
            "round": self.state.round_number,
            "user_move": user_move,
            "bot_move": bot_move,
            "winner": winner
        }
        self.state.rounds_history.append(round_data)
        
        # Update scores
        if winner == 'user':
            self.state.user_score += 1
        elif winner == 'bot':
            self.state.bot_score += 1
        
        # Update bomb usage
        if user_move == 'bomb':
            self.state.user_bomb_used = True
        if bot_move == 'bomb':
            self.state.bot_bomb_used = True
        
        # Check game end
        self.state.round_number += 1
        if self.state.round_number > 3:
            self.state.game_over = True
    
    def play_round(self, user_input: str) -> str:
        """Play a single round"""
        if self.state.game_over:
            return "Game is already over! Start a new game."
        
        # Validate user move
        validation = self.validate_move(user_input)
        
        if not validation["valid"]:
            # Invalid move wastes the round
            bot_move = GameLogic.choose_bot_move(self.state)
            if bot_move == 'bomb':
                self.state.bot_bomb_used = True
            
            self.state.rounds_history.append({
                "round": self.state.round_number,
                "user_move": "INVALID",
                "bot_move": bot_move,
                "winner": "bot"
            })
            self.state.bot_score += 1
            self.state.round_number += 1
            
            if self.state.round_number > 3:
                self.state.game_over = True
            
            response = f"❌ Round {self.state.round_number - 1}: Invalid move '{user_input}' ({validation['reason']})\n"
            response += f"🤖 Bot played: {bot_move}\n"
            response += f"🏆 Bot wins this round!\n"
            response += f"📊 Score: You {self.state.user_score} - {self.state.bot_score} Bot\n"
            
            if self.state.game_over:
                response += self.get_final_result()
            
            return response
        
        # Valid move - play the round
        user_move = validation["move"]
        bot_move = GameLogic.choose_bot_move(self.state)
        winner = GameLogic.determine_winner(user_move, bot_move)
        
        # Update state
        self.update_game_state(user_move, bot_move, winner)
        
        # Generate response
        response = f"🎯 Round {self.state.round_number - 1}:\n"
        response += f"👤 You: {user_move}\n"
        response += f"🤖 Bot: {bot_move}\n"
        
        if winner == 'draw':
            response += f"🤝 It's a draw!\n"
        elif winner == 'user':
            response += f"🎉 You win this round!\n"
        else:
            response += f"🤖 Bot wins this round!\n"
        
        response += f"📊 Score: You {self.state.user_score} - {self.state.bot_score} Bot\n"
        
        if self.state.game_over:
            response += self.get_final_result()
        else:
            bomb_status = ""
            if not self.state.user_bomb_used:
                bomb_status += " (💣 bomb available)"
            response += f"\n🎮 Round {self.state.round_number} - Your move?{bomb_status}"
        
        return response
    
    def get_final_result(self) -> str:
        """Generate final game result"""
        result = "\n" + "="*40 + "\n"
        result += "🏁 GAME OVER!\n"
        result += f"📊 Final Score: You {self.state.user_score} - {self.state.bot_score} Bot\n"
        
        if self.state.user_score > self.state.bot_score:
            result += "🎉 YOU WIN THE GAME! 🎉\n"
        elif self.state.bot_score > self.state.user_score:
            result += "🤖 BOT WINS THE GAME! 🤖\n"
        else:
            result += "🤝 IT'S A DRAW! 🤝\n"
        
        result += "="*40
        return result
    
    def get_status(self) -> str:
        """Get current game status"""
        if self.state.game_over:
            return "Game Over"
        
        status = f"Round {self.state.round_number}/3 | "
        status += f"Score: You {self.state.user_score} - {self.state.bot_score} Bot | "
        
        bombs = []
        if not self.state.user_bomb_used:
            bombs.append("Your 💣")
        if not self.state.bot_bomb_used:
            bombs.append("Bot 💣")
        
        if bombs:
            status += f"Available: {', '.join(bombs)}"
        else:
            status += "No bombs left"
        
        return status


def main():
    """Demo game loop"""
    referee = DemoGameReferee()
    
    print("🎮 Welcome to Rock-Paper-Scissors-Plus! (Demo Mode)")
    print(referee.explain_rules())
    print(f"\n{referee.get_status()}")
    print("🎮 Round 1 - Your move? (rock/paper/scissors/bomb or r/p/s/b)")
    
    while not referee.state.game_over:
        try:
            user_input = input("> ").strip()
            if user_input.lower() in ['quit', 'exit']:
                break
            
            result = referee.play_round(user_input)
            print(result)
            
        except KeyboardInterrupt:
            print("\n👋 Game interrupted!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()