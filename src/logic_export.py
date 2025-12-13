# logic_export.py (Zaktualizowana metoda export_data)

import openpyxl
from openpyxl.styles import Font, PatternFill
from .utils import parse_float

class ExcelExporter:
    @staticmethod
    def export_data(filepath, calib_data, pred_data):
        try:
            wb = openpyxl.Workbook()
            
            # --- ARKUSZ 1: KALIBRACJA ---
            ws1 = wb.active
            ws1.title = "Kalibracja"
            
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")

            ws1.append(["PARAMETRY PROCESU"])
            ws1["A1"].font = Font(bold=True)
            
            params = calib_data.get("params", {})
            
            # --- NOWE: Zapis nazw związków ---
            ws1.append(["Substancja A", params.get("name_a", "-")])
            ws1.append(["Substancja B", params.get("name_b", "-")])
            # ---------------------------------
            
            ws1.append(["Temperatura [°C]", params.get("temp", "-")])
            ws1.append(["Masa molowa A", params.get("mol_a", "-")])
            ws1.append(["Masa molowa B", params.get("mol_b", "-")])
            model_info = calib_data.get("model_info", "Nieznany")
            ws1.append(["Typ Modelu", model_info])
            ws1.append([])

            # Tabela danych
            headers_cal = ["Masa Wody [g]", "Masa A [g]", "Masa B [g]", "Gęstość [g/cm3]"]
            ws1.append(headers_cal)
            
            # Formatowanie nagłówka tabeli (teraz jest w wierszu 8, bo doszły 2 wiersze nazw)
            # Parametry zajmują 5 wierszy + 1 tytuł + 1 odstęp = 7. Tabela zaczyna się w 8.
            header_row_index = 8 
            for cell in ws1[header_row_index]:
                cell.font = header_font
                cell.fill = header_fill

            for row in calib_data.get("rows", []):
                cleaned_row = []
                for val in row:
                    num = parse_float(val)
                    cleaned_row.append(num if num is not None else val)
                ws1.append(cleaned_row)

            # --- ARKUSZ 2: WYNIKI ---
            ws2 = wb.create_sheet("Wyniki Interpolacji")
            
            headers_pred = ["Masa Wody [g]", "Masa A [g]", "Masa B [g]", "Wynik (Gęstość ± Błąd)"]
            ws2.append(headers_pred)
            
            for cell in ws2[1]:
                cell.font = header_font
                cell.fill = header_fill

            for row in pred_data.get("rows", []):
                cleaned_row = []
                for i in range(3):
                    val = row[i]
                    num = parse_float(val)
                    cleaned_row.append(num if num is not None else val)
                
                cleaned_row.append(row[3])
                ws2.append(cleaned_row)

            wb.save(filepath)
            return True, "Eksport zakończony pomyślnie."

        except Exception as e:
            return False, f"Błąd eksportu: {str(e)}"