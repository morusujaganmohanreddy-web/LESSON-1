"""
CHATBOT USING CHATTERBOT - Complete Project
Auto-fixes missing spacy model
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import sys

# ========== FIX FOR MISSING SPACY MODEL ==========
import spacy

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Spacy model not found - creating blank model to bypass error...")
    nlp = spacy.blank("en")
    
    # Trick ChatterBot into using this blank model instead
    _original_load = spacy.load
    def _patched_load(name, **kwargs):
        if name == "en_core_web_sm":
            return nlp
        return _original_load(name, **kwargs)
    spacy.load = _patched_load
# ==================================================

from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer

class ChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ChatBot Assistant")
        self.root.geometry("600x700")
        self.root.configure(bg="#f0f0f0")
        
        # Create GUI FIRST
        self.create_widgets()
        
        # Then initialize chatbot
        self.initialize_chatbot()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def initialize_chatbot(self):
        """Initialize and train the chatbot"""
        try:
            self.chatbot = ChatBot(
                'AssistantBot',
                storage_adapter='chatterbot.storage.SQLStorageAdapter',
                database_uri='sqlite:///chatbot_database.sqlite3',
                logic_adapters=[
                    'chatterbot.logic.MathematicalEvaluation',
                    'chatterbot.logic.TimeLogicAdapter',
                    'chatterbot.logic.BestMatch'
                ]
            )
            
            # Train in background
            self.train_thread = threading.Thread(target=self.train_bot, daemon=True)
            self.train_thread.start()
            
        except Exception as e:
            self.display_message("System", f"Failed to initialize: {str(e)}")
            self.enable_input()
        
    def train_bot(self):
        """Train the chatbot with custom conversation data"""
        try:
            self.display_message("System", "Training chatbot... Please wait...")
            
            trainer = ListTrainer(self.chatbot)
            
            # Rich training data for better responses
            training_data = [
                # Greetings
                "Hi", "Hello! How can I help you today?",
                "Hello", "Hi there! What can I do for you?",
                "Hey", "Hey! Nice to meet you!",
                "Good morning", "Good morning! Hope you have a great day!",
                "Good afternoon", "Good afternoon! How's your day going?",
                "Good evening", "Good evening! How can I assist you?",
                
                # Identity
                "What is your name", "I'm ChatBot, your virtual assistant!",
                "Who are you", "I'm an AI chatbot created to help you.",
                "What can you do", "I can chat with you, answer simple questions, do math, and tell time!",
                
                # Personal
                "How are you", "I'm doing great, thanks for asking! How about you?",
                "I'm fine", "That's wonderful to hear!",
                "I'm good", "Glad to hear that!",
                "I'm sad", "I'm sorry to hear that. I'm here to chat if it helps!",
                
                # Help
                "Help", "Sure! You can ask me about my name, time, math, or just chat!",
                "What should I ask", "Try asking 'What is your name?', 'What time is it?', or '2 + 2'",
                
                # Time & Date
                "What time is it", "I can tell you the current time!",
                "What is the date today", "Check your system tray, or just ask me what time it is!",
                
                # Math
                "Can you do math", "Yes! Try typing a math problem like '2 + 2'",
                
                # Fun
                "Tell me a joke", "Why don't scientists trust atoms? Because they make up everything!",
                "Another joke", "Why did the scarecrow win an award? He was outstanding in his field!",
                "Tell me a fact", "Honey never spoils. Archaeologists found 3000-year-old honey in Egyptian tombs!",
                
                # Project related
                "What is this project", "This is a ChatBot using ChatterBot and Python with a GUI interface!",
                "Who made you", "I was built by a talented developer using Python and ChatterBot library!",
                
                # Farewell
                "Bye", "Goodbye! Have a great day!",
                "Goodbye", "See you later! Take care!",
                "See you", "See you! Come back anytime!",
                "Quit", "Goodbye! It was nice chatting with you!",
                "Exit", "Alright, shutting down. Bye!",
            ]
            
            trainer.train(training_data)
            
            self.display_message("System", "Training complete! You can start chatting.")
            self.enable_input()
            
        except Exception as e:
            self.display_message("System", f"Training error: {str(e)}")
            self.display_message("System", "You can still type, but responses may be limited.")
            self.enable_input()
    
    def enable_input(self):
        """Enable input field and button safely from any thread"""
        self.root.after(0, self._enable_input_ui)
    
    def _enable_input_ui(self):
        """Actual UI update on main thread"""
        self.input_field.config(state=tk.NORMAL)
        self.send_button.config(state=tk.NORMAL)
        self.status_bar.config(text="Status: Ready")
        self.input_field.focus()
        
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Header Frame
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame,
            text="ChatBot Assistant",
            font=("Arial", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        header_label.pack(expand=True)
        
        # Chat Display Area
        chat_frame = tk.Frame(self.root, bg="#f0f0f0")
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            width=50,
            height=20,
            font=("Arial", 11),
            bg="white",
            fg="#333333",
            relief=tk.FLAT,
            borderwidth=2
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for different message types
        self.chat_display.tag_config("user", foreground="#2196F3", font=("Arial", 11, "bold"))
        self.chat_display.tag_config("bot", foreground="#4CAF50", font=("Arial", 11))
        self.chat_display.tag_config("system", foreground="#FF9800", font=("Arial", 10, "italic"))
        
        self.chat_display.config(state=tk.DISABLED)
        
        # Input Frame
        input_frame = tk.Frame(self.root, bg="#f0f0f0")
        input_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Input Field
        self.input_field = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg="white",
            fg="#333333",
            relief=tk.FLAT,
            borderwidth=2,
            state=tk.DISABLED
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=10)
        self.input_field.bind("<Return>", self.send_message)
        
        # Send Button
        self.send_button = tk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            state=tk.DISABLED,
            padx=20,
            pady=8
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Button Hover Effects
        self.send_button.bind("<Enter>", lambda e: self.send_button.configure(bg="#45a049"))
        self.send_button.bind("<Leave>", lambda e: self.send_button.configure(bg="#4CAF50"))
        
        # Status Bar
        self.status_bar = tk.Label(
            self.root,
            text="Status: Initializing...",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=("Arial", 9),
            bg="#2c3e50",
            fg="white"
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Welcome Message
        self.display_message("Bot", "Hello! I'm your virtual assistant.")
        self.display_message("Bot", "I'm getting ready... please wait!")
    
    def display_message(self, sender, message):
        """Display a message in the chat area"""
        self.root.after(0, self._insert_message, sender, message)
    
    def _insert_message(self, sender, message):
        """Actually insert message into text widget (always runs on main thread)"""
        self.chat_display.config(state=tk.NORMAL)
        
        if sender == "You":
            self.chat_display.insert(tk.END, f"You: ", "user")
            self.chat_display.insert(tk.END, f"{message}\n\n")
        elif sender == "Bot":
            self.chat_display.insert(tk.END, f"Bot: ", "bot")
            self.chat_display.insert(tk.END, f"{message}\n\n")
        elif sender == "System":
            self.chat_display.insert(tk.END, f"{message}\n\n", "system")
        
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def send_message(self, event=None):
        """Send user message and get bot response"""
        user_input = self.input_field.get().strip()
        
        if not user_input:
            return
        
        # Clear input field
        self.input_field.delete(0, tk.END)
        
        # Display user message
        self.display_message("You", user_input)
        
        # Update status
        self.status_bar.config(text="Status: Thinking...")
        
        # Get bot response in background
        response_thread = threading.Thread(
            target=self.get_bot_response,
            args=(user_input,),
            daemon=True
        )
        response_thread.start()
    
    def get_bot_response(self, user_input):
        """Get response from chatbot"""
        try:
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                self.display_message("Bot", "Goodbye! Have a great day!")
                self.root.after(1000, self.on_closing)
                return
            
            # Get response from chatbot
            response = self.chatbot.get_response(user_input)
            
            # If confidence is too low, give a fallback response
            if float(response.confidence) < 0.3:
                fallback_responses = [
                    "I'm not sure I understand. Could you rephrase that?",
                    "Interesting! Tell me more.",
                    "I'm still learning. Can you ask something else?",
                    "Hmm, I don't have an answer for that yet!"
                ]
                import random
                self.display_message("Bot", random.choice(fallback_responses))
            else:
                self.display_message("Bot", str(response))
            
            # Update status
            self.root.after(0, self.update_status, "Status: Ready")
            
        except Exception as e:
            self.display_message("Bot", "I'm still learning. Could you please rephrase that?")
            self.root.after(0, self.update_status, "Status: Ready")
    
    def update_status(self, status):
        """Update status bar"""
        self.status_bar.config(text=status)
    
    def on_closing(self):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit the ChatBot?"):
            self.root.destroy()
            sys.exit(0)

def main():
    """Main function to run the chatbot"""
    try:
        # Create main window
        root = tk.Tk()
        
        # Create application
        app = ChatbotGUI(root)
        
        # Center window on screen
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Start main loop
        root.mainloop()
        
    except ImportError as e:
        print(f"Error: Missing required module - {str(e)}")
        print("\nPlease install required modules:")
        print("pip install chatterbot chatterbot-corpus spacy")
        sys.exit(1)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()