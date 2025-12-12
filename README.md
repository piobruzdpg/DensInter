# DensInter - Ternary Density Interpolator

**DensInter** to aplikacja w języku Python przeznaczona do analizy i interpolacji gęstości roztworów trójskładnikowych (Woda + Solut A + Solut B). 

Program tworzy matematyczny model powierzchni (response surface) na podstawie ograniczonych danych eksperymentalnych, pozwalając na wyznaczanie gęstości dowolnych roztworów wraz z estymacją błędu predykcji.

## Główne Funkcjonalności

* **Inteligentne modelowanie:** Automatyczny wybór modelu (Pełny kwadratowy vs Uproszczony addytywny) w zależności od dostępnych danych.
* **Wizualizacja 3D:** Interaktywny wykres powierzchni gęstości z punktami pomiarowymi.
* **Statystyka:** Obliczanie $R^2$, RMSE oraz dynamicznego błędu predykcji (propagacja niepewności).
* **Raportowanie:** Eksport wyników do Excela (.xlsx) oraz zapis stanu projektu (.json).
* **Nowoczesne GUI:** Interfejs oparty na bibliotece CustomTkinter.

## Wymagania

* Python 3.8 lub nowszy
* Biblioteki wymienione w `requirements.txt`

## Instalacja

1.  Sklonuj repozytorium:
    ```bash
    git clone [https://github.com/TwojLogin/DensInter.git](https://github.com/TwojLogin/DensInter.git)
    cd DensInter
    ```

2.  Zalecane jest utworzenie wirtualnego środowiska:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # macOS/Linux
    # .venv\Scripts\activate   # Windows
    ```

3.  Zainstaluj zależności:
    ```bash
    pip install -r requirements.txt
    ```

## Uruchomienie

Aplikacja posiada strukturę modułową (kod źródłowy w folderze `src`). Aby uruchomić program, wywołaj plik startowy z głównego katalogu:

```bash
python main.py