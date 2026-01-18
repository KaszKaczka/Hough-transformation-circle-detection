import cv2
import os
from pathlib import Path

from preprocessing import smoothen
from edge_detection import edge_detection
from circle_detection import detect_circles
from visualization import display_and_save_results, generate_test_image
from utils import select_scenario, scenario_params, get_manual_params, get_image_path, show_menu


def process_image(image_path, scenario="roads"):
    """
    Przetwarzanie obrazu i detekcja okręgów, z parametrami zależnymi od scenariusza
    
    Funkcja wykonuje pełny pipeline przetwarzania:
    1. Wczytanie i konwersja obrazu
    2. Wygładzanie (redukcja szumu)
    3. Wykrywanie krawędzi
    4. Detekcja okręgów (transformacja Hougha)
    5. Rysowanie wyników
    """
    # Pobranie parametrów dla danego scenariusza
    if scenario == "manual":
        params = get_manual_params()
    else:
        params = scenario_params(scenario)

    # Wczytanie obrazu
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Nie można wczytać obrazu: {image_path}")
    
    # Konwersja do skali szarości
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Wygładzanie obrazu (redukcja szumu)
    print("Wygładzanie obrazu...")
    smoothed = smoothen(gray)
    
    # Wykrywanie krawędzi z parametrami scenariusza
    print(f"Wykrywanie krawędzi (threshold={params['edge_threshold']})...")
    edge_img = edge_detection(smoothed, threshold=params["edge_threshold"])
    
    # Detekcja okręgów z parametrami scenariusza
    print("Rozpoczynam detekcję okręgów...")
    circles = detect_circles(
        edge_img,
        threshold=params["circle_threshold"],
        region=params["region"],
        min_radius=params["min_radius"],
        max_radius=params["max_radius"],
    )
    print(f"Znaleziono {len(circles)} okręgów")
    
    # Rysowanie wyników na obrazie
    result = image.copy()
    for (x, y, r) in circles:
        cv2.circle(result, (x, y), r, (0, 255, 0), 3)  # Zielony okręg
        cv2.circle(result, (x, y), 2, (0, 0, 255), 3)  # Czerwony środek
    
    # Brak filtracji koloru - interesują nas wszystkie okręgi
    return result, circles, [], edge_img


def main():
    """
    Główna funkcja programu - pętla menu
    """
    while True:
        show_menu()
        choice = input("Wybierz opcję (1-3): ").strip()
        
        if choice == "1":
            # Generowanie i przetwarzanie testowego obrazu
            print("\nGenerowanie testowego obrazu...")
            test_image = generate_test_image()
            test_path = "test_image.jpg"
            cv2.imwrite(test_path, test_image)
            print(f"Wygenerowano testowy obraz: {test_path}")
            
            try:
                scenario = "general"  # Test image zawsze na ustawieniach ogólnych
                result, circles, red_circles, edge_img = process_image(test_path, scenario)
                output_path = "results/result_test.jpg"
                edge_path = "results/edges_test.jpg"
                cv2.imwrite(output_path, result)
                cv2.imwrite(edge_path, edge_img)
                print(f"Zapisano obraz krawędzi: {edge_path}")
                
                # Wyświetlanie i zapisywanie wyników
                original = cv2.imread(test_path)
                display_and_save_results(original, edge_img, result, circles, 
                                       "result_test_display.png", scenario)
            except Exception as e:
                print(f"Błąd podczas przetwarzania: {e}")
        
        elif choice == "2":
            # Przetwarzanie własnego obrazu
            try:
                image_path = get_image_path()
                if not image_path:
                    print("Nie podano ścieżki do obrazu.")
                    continue
                
                if not os.path.exists(image_path):
                    print(f"Plik nie istnieje: {image_path}")
                    continue
                
                print(f"\nPrzetwarzanie obrazu: {image_path}")
                original = cv2.imread(image_path)
                if original is None:
                    print("Nie można wczytać obrazu. Sprawdź format pliku.")
                    continue
                
                # Wybór scenariusza przez użytkownika
                scenario = select_scenario()
                result, circles, red_circles, edge_img = process_image(image_path, scenario)
                
                # Generowanie nazw plików wyjściowych
                input_path = Path(image_path)
                output_path = "results/" + input_path.stem + "_result.jpg"
                edge_path = "results/" + input_path.stem + "_edges.jpg"
                output_display = input_path.stem + "_result_display.png"
                
                # Zapisanie wyników
                cv2.imwrite(output_path, result)
                cv2.imwrite(edge_path, edge_img)
                print(f"Zapisano wynik: {output_path}")
                print(f"Zapisano obraz krawędzi: {edge_path}")
                
                # Wyświetlanie i zapisywanie wyników
                display_and_save_results(original, edge_img, result, circles, 
                                       output_display, scenario)
            except Exception as e:
                print(f"Błąd podczas przetwarzania: {e}")
        
        elif choice == "3":
            print("Do widzenia!")
            break
        
        else:
            print("Nieprawidłowa opcja. Wybierz 1, 2 lub 3.")


if __name__ == "__main__":
    main()
