# Wykrywanie okręgów z wykorzystaniem Transformacji Hougha

Projekt implementuje algorytm **Transformacji Hougha do wykrywania okręgów** w obrazach cyfrowych. Całość została zaimplementowana modułowo w języku Python, z naciskiem na czytelność, edukacyjny charakter oraz możliwość strojenia parametrów dla różnych scenariuszy (np. monety, znaki drogowe).

---

## Opis projektu

Celem projektu jest wykrywanie okręgów w obrazach przy użyciu klasycznej transformacji Hougha. Algorytm:

- redukuje szum obrazu,
- wykrywa krawędzie (Sobel + Laplacian of Gaussian),
- lokalizuje okręgi o zadanym zakresie promieni,
- wizualizuje wyniki na oryginalnym obrazie.

Projekt może być używany zarówno do **analizy rzeczywistych obrazów**, jak i do **testów na obrazach syntetycznych**.

---

## Struktura projektu

```

.
├── main.py              # Główny moduł sterujący pipeline'em
├── preprocessing.py     # Wygładzanie obrazu (filtr Gaussa)
├── edge_detection.py    # Wykrywanie krawędzi (Sobel + LoG)
├── circle_detection.py  # Transformacja Hougha (wykrywanie okręgów)
├── visualization.py     # Wizualizacja i generowanie obrazów testowych
└── utils.py             # Funkcje pomocnicze (menu, parametry scenariuszy)

```

---

## Przepływ działania programu

```

Obraz wejściowy
↓
Wygładzanie (Gaussian Blur)
↓
Wykrywanie krawędzi (Sobel + Laplacian)
↓
Transformacja Hougha
↓
Wykrycie okręgów
↓
Wizualizacja wyników

````

---

## Opis modułów

### `preprocessing.py`
**Cel:** redukcja szumu w obrazie  
- Implementuje ręczną konwolucję 2D
- Stosuje filtr Gaussa 3×3
- Poprawia ciągłość krawędzi i redukuje fałszywe detekcje

---

### `edge_detection.py`
**Cel:** wykrywanie pikseli krawędzi  
- Operatory Sobela (gradient poziomy i pionowy)
- Laplacian of Gaussian (wykrywanie przejść przez zero)
- Połączenie obu metod daje precyzyjne i stabilne krawędzie

---

### `circle_detection.py`
**Cel:** wykrywanie okręgów (rdzeń projektu)

- Implementacja transformacji Hougha z akumulatorem 3D
- Wykorzystuje binarne szablony okręgów („blueprint circle”)
- Obsługuje zakres promieni
- Adaptacyjne progowanie zależne od promienia
- Wykrywanie maksimów lokalnych w przestrzeni (r, x, y)

---

### `visualization.py`
**Cel:** wizualizacja wyników

- Rysowanie wykrytych okręgów na obrazie
- Generowanie syntetycznych obrazów testowych
- Umożliwia wizualną ocenę jakości detekcji

---

### `utils.py`
**Cel:** obsługa użytkownika i konfiguracja

- Wybór scenariusza (monety, znaki drogowe, ogólne)
- Dobór parametrów pod dany typ obrazu
- Wczytywanie obrazu z pliku

---

## Wymagania

Projekt wymaga następujących bibliotek:

- Python 3.x
- `numpy`
- `opencv-python`
- `matplotlib`

Instalacja zależności:
```bash
pip install numpy opencv-python matplotlib
````

---

## Uruchomienie

Uruchom program poleceniem:

```bash
python main.py
```

Następnie:

1. Wybierz scenariusz (lub obraz testowy)
2. Dostosuj parametry (opcjonalnie)
3. Obejrzyj wykryte okręgi na obrazie wynikowym

---

## Parametry i konfiguracja

Najważniejsze parametry algorytmu:

* **Próg krawędzi** (np. 128)

  * Za niski → dużo fałszywych krawędzi
  * Za wysoki → utrata rzeczywistych krawędzi

* **Próg Hougha** (np. 15.0)

  * Kontroluje liczbę głosów potrzebnych do detekcji okręgu

* **Region (non-maximum suppression)**

  * Zapobiega duplikatom wykryć

* **Zakres promieni** `[min_radius, max_radius]`

  * Powinien odpowiadać rozmiarom obiektów w obrazie

---