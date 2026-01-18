import numpy as np
import math
import time


def detect_circles(edge_image, threshold=15.0, 
                   region=10, min_radius=10, 
                   max_radius=100):
    """
    Wykrywanie okręgów za pomocą transformacji Hougha z metodą blueprint circle
    """
    (M, N) = edge_image.shape
    
    R = max_radius - min_radius  # Liczba różnych promieni do sprawdzenia
    
    # Inicjalizacja akumulatora 3D (promień, x, y)
    # Dodanie paddingu 2*R_max aby uniknąć przepełnienia przy głosowaniu
    # przy krawędziach obrazu
    A = np.zeros((max_radius, M + 2 * max_radius, N + 2 * max_radius))
    B = np.zeros((max_radius, M + 2 * max_radius, N + 2 * max_radius))
    
    # Preobliczenie wszystkich kątów dla przyspieszenia algorytmu
    theta = np.arange(0, 360) * np.pi / 180
    
    # Ekstrakcja współrzędnych wszystkich pikseli krawędzi
    edges = np.argwhere(edge_image > 0)
    
    if len(edges) == 0:
        return []  # Brak krawędzi - brak okręgów
    
    start_time = time.time()
    
    # Dla każdego możliwego promienia
    for val in range(R):
        r = min_radius + val
        
        # Tworzenie blueprint circle (szablonu okręgu)
        # Rozmiar: 2*(r+1) aby pomieścić pełny okręg
        bprint = np.zeros((2 * (r + 1), 2 * (r + 1)))
        (m, n) = (r + 1, r + 1)  # Środek blueprint w jego układzie współrzędnych
        
        # Budowanie blueprint - dla każdego kąta oblicz punkt okręgu
        for angle in theta:
            x = int(np.round(r * np.cos(angle)))
            y = int(np.round(r * np.sin(angle)))
            bprint[m + x, n + y] = 1  # Oznaczenie punktu okręgu
        
        # Liczba pikseli w blueprint (używana do normalizacji progu)
        constant = np.argwhere(bprint).shape[0]
        
        # Dla każdego piksela krawędzi
        for x, y in edges:
            # Centrowanie blueprint circle nad pikselem krawędzi
            # i aktualizacja akumulatora
            # Obliczanie skrajnych wartości X i Y (jak w oryginalnym kodzie)
            X_start = x - m + max_radius
            X_end = x + m + max_radius
            Y_start = y - n + max_radius
            Y_end = y + n + max_radius
            
            # Sprawdzenie granic - padding powinien być wystarczający,
            # ale sprawdzamy dla bezpieczeństwa
            if (X_start >= 0 and X_end <= A.shape[1] and 
                Y_start >= 0 and Y_end <= A.shape[2]):
                # Głosowanie: dodanie blueprint do akumulatora
                # To głosuje za wszystkie możliwe środki okręgów o promieniu r
                # które mogą przechodzić przez ten piksel krawędzi
                A[r, X_start:X_end, Y_start:Y_end] += bprint
        
        # Progowanie - adaptacyjne podejście
        # Zwiększamy próg dla większych promieni, ponieważ większe okręgi
        # naturalnie otrzymują więcej głosów (mają więcej pikseli krawędzi)
        threshold_value = threshold * constant * (1.0 + r / 100.0) / r if r > 0 else 0
        A[r][A[r] < threshold_value] = 0
    
    # Znajdowanie lokalnych maksimów z restrykcyjnym podejściem
    for r, x, y in np.argwhere(A):
        # Definiowanie sąsiedztwa wokół punktu (r, x, y)
        r_min = max(0, r - region)
        r_max = min(A.shape[0], r + region + 1)
        x_min = max(0, x - region)
        x_max = min(A.shape[1], x + region + 1)
        y_min = max(0, y - region)
        y_max = min(A.shape[2], y + region + 1)
        
        # Wycinek akumulatora w sąsiedztwie
        temp = A[r_min:r_max, x_min:x_max, y_min:y_max]
        
        if temp.size > 0:
            try:
                # Znajdowanie maksimum w sąsiedztwie
                p, a, b = np.unravel_index(np.argmax(temp), temp.shape)
                # Sprawdzenie czy to rzeczywiście maksimum lokalne
                max_val = temp[p, a, b]
                if max_val == A[r, x, y]:  # Upewnienie się, że to maksimum
                    # Zapisanie maksimum lokalnego w tablicy B
                    B[r + (p - region), x + (a - region), y + (b - region)] = 1
            except:
                continue
    
    # Usunięcie paddingu z wyniku
    result = B[:, max_radius:-max_radius, max_radius:-max_radius]
    
    # Konwersja do listy okręgów (x, y, r)
    circle_coords = np.argwhere(result)
    all_circles = [(int(y), int(x), int(r)) for r, x, y in circle_coords]
    
    # Sortowanie według promienia (od największego) dla lepszego filtrowania
    all_circles.sort(key=lambda c: c[2], reverse=True)
    
    # Dodatkowe filtrowanie duplikatów - bardziej agresywne
    circles = []
    for new_x, new_y, new_r in all_circles:
        is_duplicate = False
        for existing_x, existing_y, existing_r in circles:
            # Sprawdzenie odległości i różnicy promieni
            distance = math.sqrt((new_x - existing_x)**2 + (new_y - existing_y)**2)
            radius_diff = abs(new_r - existing_r)
            
            # Jeśli okręgi są bardzo blisko siebie, pomiń nowy (zachowaj istniejący)
            if distance < 25 and radius_diff < 15:
                is_duplicate = True
                break
        
        if not is_duplicate:
            circles.append((new_x, new_y, new_r))
    
    elapsed_time = time.time() - start_time
    print(f"Czas detekcji: {elapsed_time:.2f}s")
    
    return circles

