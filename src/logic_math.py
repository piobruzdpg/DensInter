import numpy as np
from scipy.optimize import curve_fit

class DensityModel:
    def __init__(self):
        self.params = None      # Współczynniki
        self.pcov = None        # Macierz kowariancji
        self.r_squared = 0.0
        self.rmse = 0.0
        self.is_fitted = False
        
        # Flaga: czy używamy pełnego modelu z interakcją (A*B)?
        self.use_interaction = True 
        
        self.calib_bounds = {'wa_min': 0, 'wa_max': 0, 'wb_min': 0, 'wb_max': 0}

    # --- MODEL 1: PEŁNY (Dla danych trójskładnikowych) ---
    def _model_full(self, data, c0, c1, c2, c3, c4, c5):
        """Pełny wielomian kwadratowy z członem mieszanym c5*wa*wb"""
        wa, wb = data
        return c0 + c1*wa + c2*wb + c3*wa**2 + c4*wb**2 + c5*wa*wb

    # --- MODEL 2: UPROSZCZONY (Dla danych tylko binarnych) ---
    def _model_simple(self, data, c0, c1, c2, c3, c4):
        """Wielomian bez członu mieszanego (zakłada brak interakcji A-B)"""
        wa, wb = data
        return c0 + c1*wa + c2*wb + c3*wa**2 + c4*wb**2

    def fit(self, m_water, m_a, m_b, density):
        mw = np.array(m_water, dtype=float)
        ma = np.array(m_a, dtype=float)
        mb = np.array(m_b, dtype=float)
        rho_exp = np.array(density, dtype=float)

        mtot = mw + ma + mb
        with np.errstate(divide='ignore', invalid='ignore'):
            wa = np.where(mtot > 0, ma / mtot, 0)
            wb = np.where(mtot > 0, mb / mtot, 0)

        self.calib_bounds['wa_min'], self.calib_bounds['wa_max'] = np.min(wa), np.max(wa)
        self.calib_bounds['wb_min'], self.calib_bounds['wb_max'] = np.min(wb), np.max(wb)

        # Sprawdzamy czy są punkty mieszane (z tolerancją na błędy numeryczne)
        has_ternary_points = np.any((wa > 1e-5) & (wb > 1e-5))
        
        self.use_interaction = has_ternary_points
        # Zapisujemy typ modelu jako tekst, by łatwo go użyć w Excelu/GUI
        self.model_type = "PEŁNY (Interakcyjny)" if has_ternary_points else "UPROSZCZONY (Addytywny - brak danych mieszanych!)"
        
        try:
            if self.use_interaction:
                popt, pcov = curve_fit(self._model_full, (wa, wb), rho_exp)
                model_func = self._model_full
            else:
                popt, pcov = curve_fit(self._model_simple, (wa, wb), rho_exp)
                model_func = self._model_simple

            self.params = popt
            self.pcov = pcov
            self.is_fitted = True
            
            rho_pred = model_func((wa, wb), *popt)
            residuals = rho_exp - rho_pred
            ss_res = np.sum(residuals**2)
            ss_tot = np.sum((rho_exp - np.mean(rho_exp))**2)
            
            self.r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
            self.rmse = np.sqrt(np.mean(residuals**2))

            return True, f"Model: {self.model_type}"

        except Exception as e:
            self.is_fitted = False
            self.model_type = "BŁĄD"
            return False, f"Błąd fitowania: {str(e)}"

    def predict_with_error(self, m_water, m_a, m_b):
        if not self.is_fitted:
            return None, None, False
            
        mtot = m_water + m_a + m_b
        if mtot <= 0: return 0.0, 0.0, False
        
        wa = m_a / mtot
        wb = m_b / mtot
        
        # Wybór odpowiedniej funkcji do predykcji
        if self.use_interaction:
            rho = self._model_full((wa, wb), *self.params)
            # Jacobian dla pełnego modelu [1, wa, wb, wa^2, wb^2, wa*wb]
            jacobian = np.array([1, wa, wb, wa**2, wb**2, wa*wb])
        else:
            rho = self._model_simple((wa, wb), *self.params)
            # Jacobian dla prostego modelu [1, wa, wb, wa^2, wb^2]
            jacobian = np.array([1, wa, wb, wa**2, wb**2])
        
        # Obliczenie błędu
        pred_var = jacobian @ self.pcov @ jacobian.T
        total_std = np.sqrt(pred_var + self.rmse**2)
        
        is_extrap = (wa < self.calib_bounds['wa_min'] or wa > self.calib_bounds['wa_max'] or
                     wb < self.calib_bounds['wb_min'] or wb > self.calib_bounds['wb_max'])

        return rho, total_std, is_extrap