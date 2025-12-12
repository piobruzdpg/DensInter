# logic_data.py
import json

class ProjectHandler:
    @staticmethod
    def save_project(filepath, data_dict):
        """
        Zapisuje słownik danych do pliku JSON.
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data_dict, f, indent=4, ensure_ascii=False)
            return True, "Projekt zapisany pomyślnie."
        except Exception as e:
            return False, f"Błąd zapisu: {str(e)}"

    @staticmethod
    def load_project(filepath):
        """
        Wczytuje dane z pliku JSON.
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return True, data
        except Exception as e:
            return False, f"Błąd odczytu: {str(e)}"