# gui.py
import customtkinter as ctk
import tkinter.messagebox as msg
from .utils import parse_float
from .logic_math import DensityModel
from .plotting import ResultVisualizer
from tkinter import filedialog
from .logic_data import ProjectHandler
from .logic_export import ExcelExporter

# --- ZAKŁADKA 1: KALIBRACJA (Zmodyfikowana, aby używać modelu rodzica) ---
# W pliku gui.py

class CalibrationTab(ctk.CTkFrame):
    def __init__(self, master, main_app_ref):
        super().__init__(master)
        self.app = main_app_ref 
        
        # Konfiguracja siatki
        self.grid_columnconfigure(0, weight=1) 
        self.grid_rowconfigure(3, weight=1) # Zmieniono z 2 na 3 (bo tabela spadła niżej)
        
        # --- Sekcja 0: Nazwy Substancji (NOWE) ---
        self.names_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.names_frame.grid(row=0, column=0, padx=5, pady=(5,0), sticky="ew")
        
        ctk.CTkLabel(self.names_frame, text="Nazwa Substancji A:").pack(side="left", padx=5)
        self.entry_name_a = ctk.CTkEntry(self.names_frame, width=150, placeholder_text="np. NaCl")
        self.entry_name_a.pack(side="left", padx=5)
        
        ctk.CTkLabel(self.names_frame, text="Nazwa Substancji B:").pack(side="left", padx=5)
        self.entry_name_b = ctk.CTkEntry(self.names_frame, width=150, placeholder_text="np. Sacharoza")
        self.entry_name_b.pack(side="left", padx=5)

        # --- Sekcja 1: Parametry (Przesunięte na row=1) ---
        self.params_frame = ctk.CTkFrame(self)
        self.params_frame.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
        
        ctk.CTkLabel(self.params_frame, text="Temp [°C]:").grid(row=0, column=0, padx=5)
        self.entry_temp = ctk.CTkEntry(self.params_frame, width=60)
        self.entry_temp.insert(0, "25.0")
        self.entry_temp.grid(row=0, column=1, padx=5)

        ctk.CTkLabel(self.params_frame, text="Masa mol. A:").grid(row=0, column=2, padx=5)
        self.entry_mol_a = ctk.CTkEntry(self.params_frame, width=60)
        self.entry_mol_a.insert(0, "0.0")
        self.entry_mol_a.grid(row=0, column=3, padx=5)
        
        ctk.CTkLabel(self.params_frame, text="Masa mol. B:").grid(row=0, column=4, padx=5)
        self.entry_mol_b = ctk.CTkEntry(self.params_frame, width=60)
        self.entry_mol_b.insert(0, "0.0")
        self.entry_mol_b.grid(row=0, column=5, padx=5)

        # --- Sekcja 2: Nagłówki (Przesunięte na row=2) ---
        self.headers_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.headers_frame.grid(row=2, column=0, padx=5, pady=(10, 0), sticky="ew")
        
        headers = ["Masa Wody [g]", "Masa A [g]", "Masa B [g]", "Gęstość [g/cm3]"]
        for idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(self.headers_frame, text=text, font=("Arial", 11, "bold"))
            lbl.grid(row=0, column=idx, padx=2, sticky="ew")
            self.headers_frame.grid_columnconfigure(idx, weight=1)

        # --- Sekcja 3: Scroll (Przesunięte na row=3) ---
        self.scroll_frame = ctk.CTkScrollableFrame(self, label_text="Dane Eksperymentalne")
        self.scroll_frame.grid(row=3, column=0, padx=5, pady=5, sticky="nsew")
        
        self.data_rows = [] 
        for _ in range(9):
            self.add_row()

        # --- Sekcja 4: Przyciski (Przesunięte na row=4) ---
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=4, column=0, padx=5, pady=5, sticky="ew")
        
        self.btn_add = ctk.CTkButton(self.controls_frame, text="+ Wiersz", command=self.add_row, width=80)
        self.btn_add.pack(side="left", padx=5, pady=5)
        
        self.btn_remove = ctk.CTkButton(self.controls_frame, text="- Usuń ost.", command=self.remove_last_row, width=80, fg_color="#D32F2F", hover_color="#B71C1C")
        self.btn_remove.pack(side="left", padx=5, pady=5)

        self.btn_calc = ctk.CTkButton(self.controls_frame, text="OBLICZ MODEL", command=self.on_calculate, fg_color="#388E3C", hover_color="#2E7D32")
        self.btn_calc.pack(side="right", padx=5, pady=5)

    def add_row(self):
        row_idx = len(self.data_rows)
        row_entries = []
        for col_idx in range(4):
            entry = ctk.CTkEntry(self.scroll_frame, placeholder_text="0.0")
            entry.grid(row=row_idx, column=col_idx, padx=2, pady=2, sticky="ew")
            row_entries.append(entry)
        self.scroll_frame.grid_columnconfigure((0,1,2,3), weight=1)
        self.data_rows.append(row_entries)

    def remove_last_row(self):
        if not self.data_rows: return
        last_row = self.data_rows.pop()
        for widget in last_row: widget.destroy()

    def on_calculate(self):
        # Ta metoda pozostaje bez zmian logicznych, ale dla kompletności:
        m_w, m_a, m_b, dens = [], [], [], []
        try:
            for row in self.data_rows:
                txt_mw, txt_ma, txt_mb, txt_rho = [e.get() for e in row]
                if not (txt_mw or txt_ma or txt_mb or txt_rho): continue
                v_mw = parse_float(txt_mw); v_ma = parse_float(txt_ma)
                v_mb = parse_float(txt_mb); v_rho = parse_float(txt_rho)
                if None in [v_mw, v_ma, v_mb, v_rho]: raise ValueError("Błąd danych w wierszu.")
                m_w.append(v_mw); m_a.append(v_ma); m_b.append(v_mb); dens.append(v_rho)
            
            if len(m_w) < 6:
                msg.showwarning("Info", "Minimum 6 punktów wymagane.")
                return

            success, message = self.app.model.fit(m_w, m_a, m_b, dens)
            if success:
                self.app.calibration_data = (m_w, m_a, m_b, dens)
                self.app.plotter.plot_combined(self.app.model, self.app.calibration_data, None)
                
                # Ulepszony komunikat
                msg_type = "info"
                if "UPROSZCZONY" in message:
                    msg_type = "warning"
                
                info_text = f"{message}\nR² = {self.app.model.r_squared:.4f}\nRMSE = {self.app.model.rmse:.5f}"
                
                if msg_type == "warning":
                    msg.showwarning("Sukces (z ostrzeżeniem)", info_text)
                else:
                    msg.showinfo("Sukces", info_text)
            else:
                msg.showerror("Błąd", message)
        except ValueError as ve:
            msg.showerror("Błąd danych", str(ve))

    def get_gui_data(self):
        """Zbiera dane z GUI do zapisu."""
        rows_data = []
        for row in self.data_rows:
            r_vals = [e.get() for e in row]
            rows_data.append(r_vals)
            
        params = {
            "name_a": self.entry_name_a.get(), # NOWE
            "name_b": self.entry_name_b.get(), # NOWE
            "temp": self.entry_temp.get(),
            "mol_a": self.entry_mol_a.get(),
            "mol_b": self.entry_mol_b.get()
        }

        model_type_str = "Nie wyznaczono"
        if hasattr(self.app, 'model') and self.app.model.is_fitted:
             model_type_str = getattr(self.app.model, 'model_type', "Nieznany")

        return {"params": params, "rows": rows_data}

    def set_gui_data(self, data):
        """Wypełnia GUI danymi z pliku."""
        params = data.get("params", {})
        
        # Wypełnianie nazw
        self.entry_name_a.delete(0, "end"); self.entry_name_a.insert(0, params.get("name_a", ""))
        self.entry_name_b.delete(0, "end"); self.entry_name_b.insert(0, params.get("name_b", ""))
        
        # Wypełnianie parametrów liczbowych
        self.entry_temp.delete(0, "end"); self.entry_temp.insert(0, params.get("temp", "25.0"))
        self.entry_mol_a.delete(0, "end"); self.entry_mol_a.insert(0, params.get("mol_a", "0.0"))
        self.entry_mol_b.delete(0, "end"); self.entry_mol_b.insert(0, params.get("mol_b", "0.0"))
        
        # Wypełnianie tabeli
        for row in self.data_rows:
            for widget in row: widget.destroy()
        self.data_rows = []
        
        rows_data = data.get("rows", [])
        for r_vals in rows_data:
            self.add_row()
            current_widgets = self.data_rows[-1]
            for i, val in enumerate(r_vals):
                if i < 4: current_widgets[i].insert(0, str(val))

# --- ZAKŁADKA 2: PREDYKCJA (NOWA) ---
# gui.py (fragment - podmień całą klasę PredictionTab)

class PredictionTab(ctk.CTkFrame):
    def __init__(self, master, main_app_ref):
        super().__init__(master)
        self.app = main_app_ref
        
        # Konfiguracja siatki
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Sekcja 1: Nagłówki ---
        self.headers_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.headers_frame.grid(row=1, column=0, padx=5, pady=(10, 0), sticky="ew")
        
        headers = ["Masa Wody", "Masa A", "Masa B", "Wynik: Gęstość (+/-)"]
        for idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(self.headers_frame, text=text, font=("Arial", 11, "bold"))
            lbl.grid(row=0, column=idx, padx=2, sticky="ew")
            self.headers_frame.grid_columnconfigure(idx, weight=1)

        # --- Sekcja 2: Scroll area ---
        self.scroll_frame = ctk.CTkScrollableFrame(self, label_text="Dane do interpolacji")
        self.scroll_frame.grid(row=2, column=0, padx=5, pady=5, sticky="nsew")
        self.scroll_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.pred_rows = []
        for _ in range(5): self.add_row()

        # --- Sekcja 3: Controls ---
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.grid(row=3, column=0, padx=5, pady=5, sticky="ew")
        
        self.btn_add = ctk.CTkButton(self.controls_frame, text="+ Wiersz", command=self.add_row, width=80)
        self.btn_add.pack(side="left", padx=5, pady=5)
        
        self.btn_calc = ctk.CTkButton(self.controls_frame, text="INTERPOLUJ", command=self.on_predict, fg_color="#1565C0")
        self.btn_calc.pack(side="right", padx=5, pady=5)

    def add_row(self):
        row_idx = len(self.pred_rows)
        widgets = []
        
        # 3 pola edycyjne (Wejście)
        for col in range(3):
            e = ctk.CTkEntry(self.scroll_frame, placeholder_text="0.0")
            e.grid(row=row_idx, column=col, padx=2, pady=2, sticky="ew")
            widgets.append(e)
            
        # 1 pole wynikowe (Wyjście)
        # POPRAWKA: Usunięto 'fg_color="transparent"'.
        res_entry = ctk.CTkEntry(self.scroll_frame, placeholder_text="-")
        # Ustawiamy tylko stan zablokowany i szary kolor tekstu
        res_entry.configure(state="disabled", text_color="silver") 
        res_entry.grid(row=row_idx, column=3, padx=2, pady=2, sticky="ew")
        widgets.append(res_entry)
        
        self.pred_rows.append(widgets)

    def on_predict(self):
        if not self.app.model.is_fitted:
            msg.showwarning("Brak modelu", "Najpierw wykonaj kalibrację w pierwszej zakładce!")
            return

        predictions_for_plot = []

        for row in self.pred_rows:
            mw_txt, ma_txt, mb_txt = row[0].get(), row[1].get(), row[2].get()
            entry_res = row[3]
            
            # Odblokowanie do edycji
            entry_res.configure(state="normal")
            entry_res.delete(0, "end")
            
            if not (mw_txt or ma_txt or mb_txt):
                entry_res.configure(placeholder_text="-")
                entry_res.configure(state="disabled")
                continue

            v_mw = parse_float(mw_txt)
            v_ma = parse_float(ma_txt)
            v_mb = parse_float(mb_txt)

            if None in [v_mw, v_ma, v_mb]:
                entry_res.insert(0, "Błąd danych")
                entry_res.configure(text_color="red")
                entry_res.configure(state="disabled")
                continue

            # Obliczenie
            rho, error, is_extrap = self.app.model.predict_with_error(v_mw, v_ma, v_mb)
            
            # Formatowanie wyniku            
            if is_extrap:
                res_text += " (E!)"
                entry_res.configure(text_color="orange") 
            else:
                entry_res.configure(text_color="#4CAF50") # Zielony

            is_ternary_point = (v_ma > 0 and v_mb > 0)
            is_simple_model = (not self.app.model.use_interaction)
            res_text = f"{rho:.5f} ±{error:.4f}"
            
            # Logika kolorów i ostrzeżeń
            if is_extrap:
                res_text += " (E!)"
                entry_res.configure(text_color="red") 
            elif is_simple_model and is_ternary_point:
                # Ostrzeżenie o addytywności
                res_text += " (Add!)"
                entry_res.configure(text_color="#orange") # Złoty kolor ostrzegawczy (lżejszy niż orange)
            else:
                entry_res.configure(text_color="#4CAF50") # Zielony

            entry_res.insert(0, res_text)
            entry_res.configure(state="disabled") # Blokujemy z powrotem

            predictions_for_plot.append({
                'mw': v_mw, 'ma': v_ma, 'mb': v_mb, 
                'rho': rho, 'err': error
            })

        self.app.plotter.plot_combined(self.app.model, self.app.calibration_data, predictions_for_plot)

    def get_gui_data(self):
        rows_data = []
        for row in self.pred_rows:
            # Pobieramy TERAZ WSZYSTKIE 4 KOLUMNY
            # row[0-2] to wejście, row[3] to wynik
            vals = [row[0].get(), row[1].get(), row[2].get(), row[3].get()]
            rows_data.append(vals)
        return {"rows": rows_data}

    def set_gui_data(self, data):
        for row in self.pred_rows:
            for widget in row: widget.destroy()
        self.pred_rows = []
        
        rows_data = data.get("rows", [])
        for r_vals in rows_data:
            self.add_row()
            current_widgets = self.pred_rows[-1]
            for i, val in enumerate(r_vals):
                if i < 3: 
                    current_widgets[i].insert(0, str(val))
    


# --- GŁÓWNA APLIKACJA ---
class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ternary Density Interpolator")
        self.geometry("1100x700")

        # Centralne magazyny danych i logiki
        self.model = DensityModel()
        self.calibration_data = None # Tu przechowamy surowe dane (mw, ma, mb, rho)

        # Layout
        self.grid_columnconfigure(0, weight=1, minsize=420)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # Prawy Panel (Wizualizacja) - Tworzymy go najpierw, bo potrzebny jest plotter
        self.vis_frame = ctk.CTkFrame(self, corner_radius=10)
        self.vis_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        self.plotter = ResultVisualizer(self.vis_frame)

        # Lewy Panel (Zakładki)
        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.tab_calib_frame = self.tab_view.add("1. Kalibracja")
        self.tab_pred_frame = self.tab_view.add("2. Obliczanie")
        #self.tab_approx_frame = self.tab_view.add("3. Uproszczona")

        # Wypełnianie zakładek (Przekazujemy 'self' jako referencję do app)
        self.calib_ui = CalibrationTab(self.tab_calib_frame, self)
        self.calib_ui.pack(expand=True, fill="both")
        
        self.pred_ui = PredictionTab(self.tab_pred_frame, self)
        self.pred_ui.pack(expand=True, fill="both")

        # --- PANEL PLIKÓW (Nowy element) ---
        # Dodajemy go w lewej kolumnie, pod zakładkami
        self.file_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.file_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        
        self.btn_save = ctk.CTkButton(self.file_frame, text="Zapisz Projekt", command=self.save_project_action, fg_color="#555555")
        self.btn_save.pack(side="left", fill="x", expand=True, padx=5)
        
        self.btn_load = ctk.CTkButton(self.file_frame, text="Wczytaj Projekt", command=self.load_project_action, fg_color="#555555")
        self.btn_load.pack(side="right", fill="x", expand=True, padx=5)

        self.file_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.file_frame.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        
        # Przycisk ZAPISZ
        self.btn_save = ctk.CTkButton(self.file_frame, text="Zapisz Projekt", command=self.save_project_action, fg_color="#555555", width=100)
        self.btn_save.pack(side="left", padx=2)
        
        # Przycisk WCZYTAJ
        self.btn_load = ctk.CTkButton(self.file_frame, text="Wczytaj", command=self.load_project_action, fg_color="#555555", width=80)
        self.btn_load.pack(side="left", padx=2)

        # NOWY Przycisk EXCEL (zielony odcień)
        self.btn_export = ctk.CTkButton(self.file_frame, text="XLSX", command=self.export_excel_action, fg_color="#2E7D32", width=60)
        self.btn_export.pack(side="right", padx=2)

    def export_excel_action(self):
        # 1. Pobieramy dane (podobnie jak przy zapisie)
        calib_data = self.calib_ui.get_gui_data()
        pred_data = self.pred_ui.get_gui_data()
        
        # 2. Okno dialogowe zapisu
        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Pliki Excel", "*.xlsx")]
        )
        
        if not filepath: return
        
        # 3. Wywołanie logiki eksportu
        success, msg_txt = ExcelExporter.export_data(filepath, calib_data, pred_data)
        
        if success:
            msg.showinfo("Eksport", msg_txt)
        else:
            msg.showerror("Błąd Eksportu", msg_txt)

    def save_project_action(self):
        # 1. Pobieramy dane z zakładek
        calib_data = self.calib_ui.get_gui_data()
        pred_data = self.pred_ui.get_gui_data()
        
        full_project_data = {
            "calibration": calib_data,
            "prediction": pred_data
        }
        
        # 2. Okno dialogowe zapisu
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("Pliki projektu JSON", "*.json")]
        )
        
        if not filepath: return # Anulowano
        
        # 3. Zapis
        success, msg_txt = ProjectHandler.save_project(filepath, full_project_data)
        if success:
            msg.showinfo("Zapis", msg_txt)
        else:
            msg.showerror("Błąd", msg_txt)

    def load_project_action(self):
        # 1. Okno dialogowe otwarcia
        filepath = filedialog.askopenfilename(
            filetypes=[("Pliki projektu JSON", "*.json")]
        )
        if not filepath: return
        
        # 2. Odczyt
        success, result = ProjectHandler.load_project(filepath)
        if not success:
            msg.showerror("Błąd", result)
            return
            
        data = result
        
        # 3. Rozpakowanie danych do GUI
        try:
            if "calibration" in data:
                self.calib_ui.set_gui_data(data["calibration"])
            
            if "prediction" in data:
                self.pred_ui.set_gui_data(data["prediction"])
                
            # --- TU BYŁ BŁĄD, PONIŻEJ POPRAWKA ---
            self.model = DensityModel() # Reset modelu matematycznego
            
            # Zamiast tworzyć nowy wykres, czyścimy obecny:
            self.plotter.ax.clear()
            # Opcjonalnie ustawiamy tytuł informacyjny
            self.plotter.ax.set_title("Projekt wczytany. Kliknij OBLICZ MODEL.", fontsize=10)
            # Ważne: odświeżamy widok
            self.plotter.canvas.draw()
            # -------------------------------------
            
            msg.showinfo("Wczytano", "Projekt wczytany pomyślnie.\nKliknij 'OBLICZ MODEL' w pierwszej zakładce, aby odświeżyć wykres.")
            
        except Exception as e:
            msg.showerror("Błąd danych", f"Nie udało się wczytać struktury pliku:\n{str(e)}")

if __name__ == "__main__":
    ctk.set_appearance_mode("System")
    app = MainApp()
    app.mainloop()