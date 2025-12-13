# src/logic_export.py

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
            
            ws1.append(["Substancja A", params.get("name_a", "-")])
            ws1.append(["Substancja B", params.get("name_b", "-")])
            ws1.append(["Temperatura [°C]", params.get("temp", "-")])
            ws1.append(["Masa molowa A", params.get("mol_a", "-")])
            ws1.append(["Masa molowa B", params.get("mol_b", "-")])
            
            # Typ modelu
            model_info = calib_data.get("model_info", "Nieznany")
            ws1.append(["Typ Modelu", model_info])
            ws1.append([]) # Pusty wiersz

            # Tabela danych kalibracyjnych
            headers_cal = ["Masa Wody [g]", "Masa A [g]", "Masa B [g]", "Gęstość [g/cm3]"]
            ws1.append(headers_cal)
            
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

            # --- ARKUSZ 2: WYNIKI (ZMODYFIKOWANY) ---
            ws2 = wb.create_sheet("Wyniki Interpolacji")
            
            # Teraz mamy osobne kolumny na Gęstość i Błąd
            headers_pred = ["Masa Wody [g]", "Masa A [g]", "Masa B [g]", "Gęstość [g/cm3]", "Błąd [+/-]", "Uwagi"]
            ws2.append(headers_pred)
            
            for cell in ws2[1]:
                cell.font = header_font
                cell.fill = header_fill

            for row in pred_data.get("rows", []):
                cleaned_row = []
                # 1. Trzy pierwsze kolumny to masy (liczby)
                for i in range(3):
                    val = row[i]
                    num = parse_float(val)
                    cleaned_row.append(num if num is not None else val)
                
                # 2. Parsowanie wyniku (row[3] to np. "1.04967 ±0.0005 (Add!)")
                raw_result = row[3]
                
                density_val = raw_result
                error_val = ""
                note_val = ""

                # Sprawdzamy, czy wynik zawiera znak "±", co oznacza poprawną liczbę z błędem
                if raw_result and "±" in raw_result:
                    try:
                        parts = raw_result.split("±")
                        density_str = parts[0].strip() # Część przed plusem/minusem
                        rest = parts[1].strip()        # Część po (błąd + ewentualne uwagi)
                        
                        # Próba wyciągnięcia samej liczby błędu (oddzielonej spacją od uwag)
                        rest_parts = rest.split(" ")
                        error_str = rest_parts[0]
                        
                        # Jeśli jest coś więcej po błędzie (np. "(Add!)"), to są to uwagi
                        if len(rest_parts) > 1:
                            note_val = " ".join(rest_parts[1:])
                        
                        # Konwersja na floaty
                        density_val = float(density_str)
                        error_val = float(error_str)
                        
                    except ValueError:
                        # W razie problemów z parsowaniem, zostawiamy tekst
                        pass
                
                cleaned_row.append(density_val)
                cleaned_row.append(error_val)
                cleaned_row.append(note_val)
                
                ws2.append(cleaned_row)

            wb.save(filepath)
            return True, "Eksport zakończony pomyślnie."

        except Exception as e:
            return False, f"Błąd eksportu: {str(e)}"