"""
User interface for Language Translation Tool
Tkinter-based GUI for translation application
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import logging

logger = logging.getLogger(__name__)


class TranslatorWindow:
    """Main application window for the translation tool"""
    
    def __init__(self, controller, language_map):
        """
        Initialize the UI with reference to controller
        
        Args:
            controller: TranslationController instance
            language_map: Dictionary of language codes to names
        """
        self.controller = controller
        self.language_map = language_map
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Language Translation Tool")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Configure grid weights for responsive layout
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Create UI components
        self._create_widgets()
        
        logger.info("UI initialized")
    
    def _create_widgets(self):
        """Create and layout all UI widgets"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_rowconfigure(3, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="Language Translation Tool",
            font=('Arial', 16, 'bold')
        )
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Input section
        self._create_input_section(main_frame)
        
        # Language selection and translate button
        self._create_language_section(main_frame)
        
        # Output section
        self._create_output_section(main_frame)
        
        # Action buttons (Copy, TTS)
        self._create_action_buttons(main_frame)
        
        # Status bar
        self._create_status_bar(main_frame)
    
    def _create_input_section(self, parent):
        """Create input text area"""
        # Input label
        input_label = ttk.Label(parent, text="Enter text to translate:", font=('Arial', 10, 'bold'))
        input_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 2))
        
        # Input text area
        self.input_text = scrolledtext.ScrolledText(
            parent,
            wrap=tk.WORD,
            width=70,
            height=10,
            font=('Arial', 10)
        )
        self.input_text.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
    
    def _create_language_section(self, parent):
        """Create language selection dropdowns and translate button"""
        lang_frame = ttk.Frame(parent)
        lang_frame.grid(row=3, column=0, pady=10)
        
        # Source language
        ttk.Label(lang_frame, text="From:", font=('Arial', 10)).grid(row=0, column=0, padx=5)
        
        self.source_lang_var = tk.StringVar()
        self.source_lang_combo = ttk.Combobox(
            lang_frame,
            textvariable=self.source_lang_var,
            values=self._get_language_list(),
            state='readonly',
            width=25
        )
        self.source_lang_combo.grid(row=0, column=1, padx=5)
        self.source_lang_combo.set("English (en)")
        
        # Arrow
        ttk.Label(lang_frame, text="→", font=('Arial', 14)).grid(row=0, column=2, padx=10)
        
        # Target language
        ttk.Label(lang_frame, text="To:", font=('Arial', 10)).grid(row=0, column=3, padx=5)
        
        self.target_lang_var = tk.StringVar()
        self.target_lang_combo = ttk.Combobox(
            lang_frame,
            textvariable=self.target_lang_var,
            values=self._get_language_list(),
            state='readonly',
            width=25
        )
        self.target_lang_combo.grid(row=0, column=4, padx=5)
        self.target_lang_combo.set("Spanish (es)")
        
        # Translate button
        self.translate_button = ttk.Button(
            lang_frame,
            text="Translate",
            command=self.controller.handle_translate_request,
            width=15
        )
        self.translate_button.grid(row=0, column=5, padx=20)
    
    def _create_output_section(self, parent):
        """Create output text area"""
        # Output label
        output_label = ttk.Label(parent, text="Translation:", font=('Arial', 10, 'bold'))
        output_label.grid(row=4, column=0, sticky=tk.W, pady=(10, 2))
        
        # Output text area
        self.output_text = scrolledtext.ScrolledText(
            parent,
            wrap=tk.WORD,
            width=70,
            height=10,
            font=('Arial', 10),
            state='disabled'
        )
        self.output_text.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Placeholder text
        self._set_output_placeholder()
    
    def _create_action_buttons(self, parent):
        """Create copy and TTS buttons"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=6, column=0, pady=10)
        
        # Copy button
        self.copy_button = ttk.Button(
            button_frame,
            text="📋 Copy to Clipboard",
            command=self.controller.handle_copy_request,
            state='disabled',
            width=20
        )
        self.copy_button.grid(row=0, column=0, padx=10)
        
        # Text-to-Speech button
        self.tts_button = ttk.Button(
            button_frame,
            text="🔊 Text-to-Speech",
            command=self.controller.handle_tts_request,
            state='disabled',
            width=20
        )
        self.tts_button.grid(row=0, column=1, padx=10)
    
    def _create_status_bar(self, parent):
        """Create status bar at bottom"""
        self.status_label = ttk.Label(
            parent,
            text="Ready",
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=('Arial', 9)
        )
        self.status_label.grid(row=7, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def _get_language_list(self):
        """Get formatted list of languages for dropdown"""
        languages = []
        for code, name in sorted(self.language_map.items(), key=lambda x: x[1]):
            # Capitalize first letter of each word
            formatted_name = name.title()
            languages.append(f"{formatted_name} ({code})")
        return languages
    
    def _extract_language_code(self, selection):
        """Extract language code from dropdown selection"""
        if not selection:
            return ""
        # Extract code from format "Language Name (code)"
        if '(' in selection and ')' in selection:
            return selection.split('(')[1].split(')')[0]
        return ""
    
    def _set_output_placeholder(self):
        """Set placeholder text in output area"""
        self.output_text.config(state='normal')
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(1.0, "Translation will appear here...")
        self.output_text.config(state='disabled', foreground='gray')
    
    def get_input_text(self) -> str:
        """
        Retrieve text from input field
        
        Returns:
            Input text string
        """
        return self.input_text.get(1.0, tk.END).strip()
    
    def get_source_language(self) -> str:
        """
        Get selected source language code
        
        Returns:
            Source language code
        """
        return self._extract_language_code(self.source_lang_var.get())
    
    def get_target_language(self) -> str:
        """
        Get selected target language code
        
        Returns:
            Target language code
        """
        return self._extract_language_code(self.target_lang_var.get())
    
    def set_output_text(self, text: str):
        """
        Display translated text in output area
        
        Args:
            text: Translated text to display
        """
        self.output_text.config(state='normal', foreground='black')
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(1.0, text)
        self.output_text.config(state='disabled')
    
    def show_error(self, message: str):
        """
        Display error message
        
        Args:
            message: Error message to display
        """
        self.status_label.config(text=f"❌ Error: {message}", foreground='red')
        logger.error(f"UI Error: {message}")
    
    def show_status(self, message: str):
        """
        Display status message
        
        Args:
            message: Status message to display
        """
        self.status_label.config(text=f"✓ {message}", foreground='green')
        logger.info(f"UI Status: {message}")
    
    def enable_copy_button(self):
        """Enable copy functionality"""
        self.copy_button.config(state='normal')
    
    def enable_tts_button(self):
        """Enable text-to-speech functionality"""
        self.tts_button.config(state='normal')
    
    def run(self):
        """Start the Tkinter main loop"""
        logger.info("Starting UI main loop")
        self.root.mainloop()
    
    def destroy(self):
        """Close the window"""
        self.root.destroy()
