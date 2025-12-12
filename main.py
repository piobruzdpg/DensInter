# main.py
import customtkinter as ctk
from src.gui import MainApp

if __name__ == "__main__":
    ctk.set_appearance_mode("System")  # Obsługa trybu ciemnego/jasnego macOS
    ctk.set_default_color_theme("blue") 
    
    app = MainApp()
    app.mainloop()