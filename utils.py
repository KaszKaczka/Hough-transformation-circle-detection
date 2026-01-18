from pathlib import Path


def select_scenario():
    """
    Pyta użytkownika o typ obrazu, aby dobrać odpowiednie parametry
    """
    print("\nWybierz typ obrazu / scenariusz:")
    print("1. Ogólne")
    print("2. Monety")
    print("3. Znaki drogowe")
    print("4. Wyniki testu kometowego")
    print("5. Ręcznie (własne parametry)")
    choice = input("Wybór (1/2/3/4/5) [domyślnie 1]: ").strip()
    if choice == "5":
        return "manual"
    if choice == "2":
        return "coins"
    if choice == "3":
        return "roads"
    if choice == "4":
        return "comet"
    # domyślnie scenariusz ogólny
    return "general"


def scenario_params(scenario):
    """
    Zwraca zestaw parametrów dopasowanych do scenariusza
    
    Różne typy obrazów wymagają różnych parametrów:
    - Znaki drogowe: wyższy próg krawędzi (mniej szumu), większe promienie
    - Monety: niższy próg krawędzi (drobne szczegóły), mniejsze promienie
    - Wyniki testu kometowego: bardzo czułe parametry dla małych „kulek”
    - Ogólne: parametry uniwersalne
    """
    if scenario == "coins":
        return {
            "edge_threshold": 70,      # Niższy próg - monety mają drobne szczegóły
            "circle_threshold": 10.0,  # Średni próg głosowania
            "region": 10,              # Standardowy rozmiar sąsiedztwa
            "min_radius": 12,          # Małe monety
            "max_radius": 70,          # Duże monety
        }
    if scenario == "roads":
        return {
            "edge_threshold": 110,     # Wyższy próg - mniej szumu z tła
            "circle_threshold": 16.0,   # Wyższy próg - mniej fałszywych wykryć
            "region": 10,              # Standardowy rozmiar sąsiedztwa
            "min_radius": 25,          # Średnie znaki
            "max_radius": 90,          # Duże znaki
        }
    if scenario == "comet":
        # Parametry dopasowane do małych, niebieskich „kulek” na czarnym tle
        # na podstawie Twoich udanych ustawień: 20, 4, 5, 10, 95
        return {
            "edge_threshold": 20,      # Niski próg - wysoka czułość na słabe krawędzie
            "circle_threshold": 4.0,   # Niższy próg głosowania Hougha
            "region": 5,               # Małe sąsiedztwo - komórki są niewielkie
            "min_radius": 10,          # Dolna granica promienia
            "max_radius": 95,          # Górna granica (można później zawęzić)
        }
    # general / default
    return {
        "edge_threshold": 80,         # Średni próg
        "circle_threshold": 10.5,      # Średni próg głosowania
        "region": 12,                  # Nieco większe sąsiedztwo
        "min_radius": 20,              # Szeroki zakres
        "max_radius": 95,              # Szeroki zakres
    }


def get_manual_params():
    """
    Pobiera od użytkownika ręcznie wybrane parametry detekcji okręgów.

    Zwraca słownik w tym samym formacie co scenario_params().
    Puste wejście powoduje użycie wartości domyślnych (scenariusz ogólny).
    """
    # Domyślne wartości bazujące na scenariuszu ogólnym
    default = scenario_params("general")

    print("\nRęczne ustawianie parametrów transformacji Hougha.")
    print("Pozostaw puste, aby użyć wartości domyślnej w nawiasie.\n")

    def ask_int(prompt, default_value):
        txt = input(f"{prompt} [{default_value}]: ").strip()
        if not txt:
            return default_value
        try:
            return int(txt)
        except ValueError:
            print("Nieprawidłowa wartość, używam domyślnej.")
            return default_value

    def ask_float(prompt, default_value):
        txt = input(f"{prompt} [{default_value}]: ").strip()
        if not txt:
            return default_value
        try:
            return float(txt.replace(",", "."))
        except ValueError:
            print("Nieprawidłowa wartość, używam domyślnej.")
            return default_value

    edge_th = ask_int("Próg wykrywania krawędzi (edge_threshold)", default["edge_threshold"])
    circle_th = ask_float("Próg głosowania Hougha (circle_threshold)", default["circle_threshold"])
    region = ask_int("Rozmiar sąsiedztwa dla maksimów lokalnych (region)", default["region"])
    min_r = ask_int("Minimalny promień okręgu (min_radius)", default["min_radius"])
    max_r = ask_int("Maksymalny promień okręgu (max_radius)", default["max_radius"])

    if max_r <= min_r:
        print("Uwaga: max_radius <= min_radius, przywracam wartości domyślne promieni.")
        min_r = default["min_radius"]
        max_r = default["max_radius"]

    return {
        "edge_threshold": edge_th,
        "circle_threshold": circle_th,
        "region": region,
        "min_radius": min_r,
        "max_radius": max_r,
    }


def get_image_path():
    """
    Pobieranie ścieżki do obrazu przez wybór pliku
    """
    print("\nWprowadź ścieżkę do obrazu (lub naciśnij Enter, aby wybrać plik):")
    path = input("> ").strip()
    
    if not path:
        # Prosty wybór pliku - wyświetl dostępne obrazy w katalogu
        print("\nDostępne obrazy w bieżącym katalogu:")
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
        current_dir = Path('.')
        image_files = []
        
        # Wyszukiwanie plików obrazów
        for ext in image_extensions:
            image_files.extend(list(current_dir.glob(f'*{ext}')))
            image_files.extend(list(current_dir.glob(f'*{ext.upper()}')))
        
        if image_files:
            # Wyświetlenie listy (maksymalnie 20 plików)
            for i, img_file in enumerate(image_files[:20], 1):
                print(f"  {i}. {img_file.name}")
            
            if len(image_files) > 20:
                print(f"  ... i {len(image_files) - 20} więcej")
            
            print("\nWprowadź numer pliku lub pełną ścieżkę:")
            choice = input("> ").strip()
            
            try:
                file_num = int(choice)
                if 1 <= file_num <= len(image_files):
                    return str(image_files[file_num - 1])
            except ValueError:
                pass
            
            if choice:
                return choice
        else:
            print("Nie znaleziono obrazów w bieżącym katalogu.")
            print("Wprowadź pełną ścieżkę do obrazu:")
            return input("> ").strip()
    
    return path


def show_menu():
    """
    Wyświetlanie menu głównego programu
    """
    print("\n" + "=" * 50)
    print("DETEKCJA OKRĘGÓW ZA POMOCĄ TRANSFORMACJI HOUGHA")
    print("=" * 50)
    print("1. Przetwórz testowy obraz")
    print("2. Przetwórz własny obraz")
    print("3. Wyjście")
    print("=" * 50)

