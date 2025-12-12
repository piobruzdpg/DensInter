# plotting.py
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class ResultVisualizer:
    def __init__(self, master_frame):
        self.master_frame = master_frame
        self.figure = None
        self.canvas = None
        self.ax = None
        self._init_plot()

    def _init_plot(self):
        self.figure = plt.Figure(figsize=(5, 4), dpi=100)
        self.ax = self.figure.add_subplot(111, projection='3d')
        self.ax.set_title("Oczekiwanie na dane...", fontsize=10)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.master_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(expand=True, fill="both")

    def plot_combined(self, model, calib_data, pred_data=None):
        """
        Rysuje wszystko naraz: Kalibrację (czerwone) i Predykcję (czarne + błędy).
        calib_data = (mw, ma, mb, rho)
        pred_data = list of dicts {'mw', 'ma', 'mb', 'rho', 'err'}
        """
        self.ax.clear()
        
        # --- 1. Rysowanie Kalibracji (Czerwone punkty) ---
        if calib_data:
            cmw, cma, cmb, crho = calib_data
            # Zabezpieczenie zer
            safe_mw = np.array(cmw)
            safe_mw[safe_mw == 0] = 1e-9
            
            x_cal = np.array(cma) / safe_mw
            y_cal = np.array(cmb) / safe_mw
            self.ax.scatter(x_cal, y_cal, crho, c='r', marker='o', label='Kalibracja', alpha=0.6)

            # Rysowanie powierzchni (jeśli model jest fitted)
            if model.is_fitted:
                x_range = np.linspace(min(x_cal)*0.9, max(x_cal)*1.1, 20)
                y_range = np.linspace(min(y_cal)*0.9, max(y_cal)*1.1, 20)
                X_grid, Y_grid = np.meshgrid(x_range, y_range)
                
                mw_ref = 100.0
                ma_grid = X_grid * mw_ref
                mb_grid = Y_grid * mw_ref
                
                Z_grid = np.zeros_like(X_grid)
                rows, cols = X_grid.shape
                for i in range(rows):
                    for j in range(cols):
                        val, _, _ = model.predict_with_error(mw_ref, ma_grid[i,j], mb_grid[i,j])
                        Z_grid[i,j] = val
                
                self.ax.plot_surface(X_grid, Y_grid, Z_grid, alpha=0.3, cmap='viridis', edgecolor='none')

        # --- 2. Rysowanie Predykcji (Czarne punkty + Error Bars) ---
        if pred_data:
            px, py, pz, perr = [], [], [], []
            for p in pred_data:
                mw_val = p['mw'] if p['mw'] > 0 else 1e-9
                px.append(p['ma'] / mw_val)
                py.append(p['mb'] / mw_val)
                pz.append(p['rho'])
                perr.append(p['err'])
            
            # Punkty
            self.ax.scatter(px, py, pz, c='k', marker='^', s=50, label='Szukane', depthshade=False)
            
            # Error bars (pionowe linie)
            for xi, yi, zi, ei in zip(px, py, pz, perr):
                self.ax.plot([xi, xi], [yi, yi], [zi - ei, zi + ei], color='k', linewidth=1.5)

        # --- 3. Kosmetyka ---
        self.ax.set_xlabel('Ratio A (ma/mw)')
        self.ax.set_ylabel('Ratio B (mb/mw)')
        self.ax.set_zlabel('Gęstość')
        self.canvas.draw()