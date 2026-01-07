"""
AI Game Referee for Rock-Paper-Scissors-Plus
A minimal chatbot that referees a best-of-3 game between user and bot.
"""

import json
import random
from typing import Dict, List, Optional, Literal
from dataclasses import dataclass, asdict
from google import genai
from google.genai import types


@dataclass
class GameState:
    """Game state model - tracks all game information"""
    round_number: int = 1
    user_score: int = 0
    bot_score: int = 0
    user_bomb_used: bool = False
    bot_bomb_used: bool = False
    game_over: bool = False
    rounds_history: List[Dict] = None
    
    def __post_init__(self):
        if self.rounds_history is None:
            self.rounds_history = []
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'GameState':
        return cls(**data)


class GameLogic:
    """Pure game logic - no state mutation"""
    
    VALID_MOVES = {'rock', 'paper', 'scissors', 'bomb'}
    MOVE_ALIASES = {
        'r': 'rock', 'p': 'paper', 's': 'scissors', 'b': 'bomb',
        'stone': 'rock', 'scissor': 'scissors'
    }
    
    @staticmethod
    def normalize_move(user_input: str) -> Optional[str]:
        """Normalize user input to valid move or None"""
        move = user_input.lower().strip()
        if move in GameLogic.VALID_MOVES:
            return move
        return GameLogic.MOVE_ALIASES.get(move)
    
    @staticmethod
    def determine_winner(user_move: str, bot_move: str) -> str:
        """Determine round winner. Returns 'user', 'bot', or 'draw'"""
        if user_move == bot_move:
            return 'draw'
        
        # Bomb logic
        if user_move == 'bomb' and bot_move != 'bomb':
            return 'user'
        if bot_move == 'bomb' and user_move != 'bomb':
            return 'bot'
        
        # Standard RPS logic
        winning_moves = {
            'rock': 'scissors',
            'paper': 'rock', 
            'scissors': 'paper'
        }
        
        if winning_moves.get(user_move) == bot_move:
            return 'user'
        return 'bot'
    
    @staticmethod
    def choose_bot_move(state: GameState) -> str:
        """Bot move selection strategy"""
        available_moves = ['rock', 'paper', 'scissors']
        
        # Use bomb strategically in final round if not used
        if not state.bot_bomb_used and state.round_number == 3:
            if state.user_score >= state.bot_score:  # Need to win
                return 'bomb'
        
        return random.choice(available_moves)


# ADK Tool Definitions
update_game_state_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="update_game_state",
            description="Update the game state after a round",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "user_move": types.Schema(type=types.Type.STRING),
                    "bot_move": types.Schema(type=types.Type.STRING),
                    "winner": types.Schema(type=types.Type.STRING),
                    "current_state": types.Schema(type=types.Type.STRING)
                },
                required=["user_move", "bot_move", "winner", "current_state"]
            )
        )
    ]
)

validate_move_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="validate_move",
            description="Validate user input and check if move is allowed",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "user_input": types.Schema(type=types.Type.STRING),
                    "current_state": types.Schema(type=types.Type.STRING)
                },
                required=["user_input", "current_state"]
            )
        )
    ]
)


class GameReferee:
    """Main game referee agent"""
    
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)
        self.state = GameState()
        self.tools = [update_game_state_tool, validate_move_tool]
    
    def explain_rules(self) -> str:
        """Explain game rules in ≤5 lines"""
        return """🎮 ROCK-PAPER-SCISSORS-PLUS RULES:
• Best of 3 rounds: rock beats scissors, paper beats rock, scissors beats paper
• Special move: BOMB beats everything (except bomb vs bomb = draw)
• Each player can use bomb only ONCE per game
• Invalid moves waste your round
• Game ends automatically after 3 rounds"""
    def validate_move(self, user_input: str) -> Dict:
        """Validate user move using ADK tool"""
        try:
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=f"Validate this move: '{user_input}' for current game state",
                tools=self.tools,
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(
                        mode=types.FunctionCallingConfig.Mode.ANY,
                        allowed_function_names=["validate_move"]
                    )
                )
            )
            
            # Process tool call
            if response.candidates[0].content.parts[0].function_call:
                function_call = response.candidates[0].content.parts[0].function_call
                if function_call.name == "validate_move":
                    # Manual validation logic
                    normalized_move = GameLogic.normalize_move(user_input)
                    
                    if not normalized_move:
                        return {"valid": False, "move": None, "reason": "Invalid move"}
                    
                    if normalized_move == 'bomb' and self.state.user_bomb_used:
                        return {"valid": False, "move": None, "reason": "Bomb already used"}
                    
                    return {"valid": True, "move": normalized_move, "reason": "Valid move"}
            
        except Exception as e:
            # Fallback to direct validation
            normalized_move = GameLogic.normalize_move(user_input)
            
            if not normalized_move:
                return {"valid": False, "move": None, "reason": "Invalid move"}
            
            if normalized_move == 'bomb' and self.state.user_bomb_used:
                return {"valid": False, "move": None, "reason": "Bomb already used"}
            
            return {"valid": True, "move": normalized_move, "reason": "Valid move"}
    
    def update_game_state(self, user_move: str, bot_move: str, winner: str) -> None:
        """Update game state using ADK tool"""
        try:
            # Use ADK for structured state update
            response = self.client.models.generate_content(
                model='gemini-2.0-flash-exp',
                contents=f"Update game state: user={user_move}, bot={bot_move}, winner={winner}",
                tools=self.tools,
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(
                        mode=types.FunctionCallingConfig.Mode.ANY,
                        allowed_function_names=["update_game_state"]
                    )
                )
            )
        except Exception:
            pass  # Continue with manual update
        
        # Manual state update (core logic)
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
    """Main game loop for CLI testing"""
    import os
    
    # You'll need to set your Google AI API key
    api_key = os.getenv('GOOGLE_AI_API_KEY')
    if not api_key:
        print("Please set GOOGLE_AI_API_KEY environment variable")
        return
    
    referee = GameReferee(api_key)
    
    print("🎮 Welcome to Rock-Paper-Scissors-Plus!")
    print(referee.explain_rules())
    print(f"\n{referee.get_status()}")
    print("🎮 Round 1 - Your move? (rock/paper/scissors/bomb)")
    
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