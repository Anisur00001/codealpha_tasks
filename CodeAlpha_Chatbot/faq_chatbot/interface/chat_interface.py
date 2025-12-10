"""
Chat Interface component for user interaction via CLI.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List
try:
    from colorama import Fore, Style, init as colorama_init
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False


@dataclass
class ChatMessage:
    """Represents a single chat message."""
    sender: str  # "user" or "bot"
    content: str
    timestamp: datetime


class ChatInterface:
    """Provides CLI-based chat interface for the FAQ chatbot."""
    
    def __init__(self, chatbot):
        """
        Initialize the chat interface.
        
        Args:
            chatbot: FAQChatbot instance
        """
        self.chatbot = chatbot
        self.conversation_history: List[ChatMessage] = []
        
        # Initialize colorama if available
        if COLORAMA_AVAILABLE:
            colorama_init(autoreset=True)
    
    def start(self) -> None:
        """
        Start the chat interface main loop.
        
        This displays a welcome message and enters an interactive loop
        where users can ask questions until they choose to quit.
        """
        self.show_welcome()
        
        while True:
            try:
                # Get user input
                user_input = self.get_user_input()
                
                # Check for commands
                if user_input.lower() in ['quit', 'exit']:
                    self.show_goodbye()
                    break
                elif user_input.lower() == 'help':
                    self.show_help()
                    continue
                elif not user_input.strip():
                    continue
                
                # Add user message to history
                user_message = ChatMessage(
                    sender="user",
                    content=user_input,
                    timestamp=datetime.now()
                )
                self.conversation_history.append(user_message)
                
                # Get answer from chatbot
                answer = self.chatbot.get_answer(user_input)
                
                # Add bot message to history
                bot_message = ChatMessage(
                    sender="bot",
                    content=answer,
                    timestamp=datetime.now()
                )
                self.conversation_history.append(bot_message)
                
                # Display bot response
                self.display_message("bot", answer)
                
            except KeyboardInterrupt:
                print()  # New line after ^C
                self.show_goodbye()
                break
            except Exception as e:
                error_msg = f"An error occurred: {str(e)}"
                self.display_message("error", error_msg)
    
    def display_message(self, sender: str, message: str) -> None:
        """
        Display a message with appropriate formatting.
        
        Args:
            sender: Message sender ("user", "bot", or "error")
            message: Message content
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if COLORAMA_AVAILABLE:
            if sender == "user":
                print(f"{Fore.CYAN}[{timestamp}] You: {Style.RESET_ALL}{message}")
            elif sender == "bot":
                print(f"{Fore.GREEN}[{timestamp}] Bot: {Style.RESET_ALL}{message}")
            elif sender == "error":
                print(f"{Fore.RED}[{timestamp}] Error: {Style.RESET_ALL}{message}")
            else:
                print(f"[{timestamp}] {sender}: {message}")
        else:
            # Fallback without colors
            print(f"[{timestamp}] {sender.capitalize()}: {message}")
    
    def get_user_input(self) -> str:
        """
        Get input from the user.
        
        Returns:
            User input string
        """
        if COLORAMA_AVAILABLE:
            prompt = f"{Fore.CYAN}You: {Style.RESET_ALL}"
        else:
            prompt = "You: "
        
        return input(prompt)
    
    def show_welcome(self) -> None:
        """Display welcome message."""
        welcome_text = """
╔════════════════════════════════════════════════════════════╗
║           Welcome to the FAQ Chatbot!                      ║
╚════════════════════════════════════════════════════════════╝

I'm here to answer your frequently asked questions.
Type your question and press Enter to get an answer.

Commands:
  - Type 'help' for assistance
  - Type 'quit' or 'exit' to end the conversation
  - Press Ctrl+C to exit at any time

Let's get started!
"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.YELLOW}{welcome_text}{Style.RESET_ALL}")
        else:
            print(welcome_text)
    
    def show_goodbye(self) -> None:
        """Display goodbye message."""
        goodbye_text = """
╔════════════════════════════════════════════════════════════╗
║     Thank you for using the FAQ Chatbot!                   ║
║     Have a great day!                                      ║
╚════════════════════════════════════════════════════════════╝
"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.YELLOW}{goodbye_text}{Style.RESET_ALL}")
        else:
            print(goodbye_text)
    
    def show_help(self) -> None:
        """Display help message."""
        help_text = """
╔════════════════════════════════════════════════════════════╗
║                    Help Information                        ║
╚════════════════════════════════════════════════════════════╝

How to use this chatbot:
  1. Type your question in natural language
  2. Press Enter to submit
  3. The bot will find the most relevant answer from the FAQ database

Available commands:
  - help  : Show this help message
  - quit  : Exit the chatbot
  - exit  : Exit the chatbot

Tips:
  - Be specific with your questions
  - If you don't get a good answer, try rephrasing
  - The bot works best with questions similar to the FAQ database
"""
        if COLORAMA_AVAILABLE:
            print(f"{Fore.CYAN}{help_text}{Style.RESET_ALL}")
        else:
            print(help_text)
    
    def get_conversation_history(self) -> List[ChatMessage]:
        """
        Get the conversation history.
        
        Returns:
            List of ChatMessage objects in chronological order
        """
        return self.conversation_history.copy()
    
    def clear_history(self) -> None:
        """Clear the conversation history."""
        self.conversation_history.clear()
