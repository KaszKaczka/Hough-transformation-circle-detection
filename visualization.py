import numpy as np
import cv2
import matplotlib.pyplot as plt


def display_and_save_results(original, edge_image, 
                             result, 
                             all_circles,
                             output_path,
                             scenario):
    """
    Wyświetlanie i zapisywanie wyników detekcji
    """
    # Tworzenie wykresu z trzema obrazami obok siebie
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    # Oryginalny obraz (konwersja BGR -> RGB dla matplotlib)
    axes[0].imshow(cv2.cvtColor(original, cv2.COLOR_BGR2RGB))
    axes[0].set_title('Oryginalny obraz')
    axes[0].axis('off')
    
    # Wykryte krawędzie (skala szarości)
    axes[1].imshow(edge_image, cmap='gray')
    axes[1].set_title('Wykryte krawędzie')
    axes[1].axis('off')
    
    # Wynik z wykrytymi okręgami
    axes[2].imshow(cv2.cvtColor(result, cv2.COLOR_BGR2RGB))
    axes[2].set_title(f'Wykryte okręgi ({len(all_circles)})')
    axes[2].axis('off')
    
    # Zapisanie wyników
    plt.tight_layout()
    output_path = "results/" + output_path
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"Zapisano wynik: {output_path}")
    plt.show()
    
    print(f"\nWykryto {len(all_circles)} okręgów")


def generate_test_image():
    """
    Generowanie testowego obrazu z losowymi okręgami
    """
    # Losowy rozmiar obrazu (ale rozsądny)
    height = np.random.randint(500, 800)
    width = np.random.randint(700, 1000)
    image = np.ones((height, width, 3), dtype=np.uint8) * 200  # Szare tło
    
    # Losowa ilość okręgów (od 3 do 10)
    num_circles = np.random.randint(3, 11)
    
    # Możliwe wartości prędkości (dla znaków drogowych)
    speed_values = ["30", "40", "50", "60", "70", "80", "90", "100", "120"]
    
    print(f"Generowanie {num_circles} losowych okręgów...")
    
    for i in range(num_circles):
        # Losowy promień (od 30 do 80)
        r = np.random.randint(30, 81)
        
        # Losowa pozycja (z marginesem, aby okręg zmieścił się w obrazie)
        margin = r + 20
        x = np.random.randint(margin, width - margin)
        y = np.random.randint(margin, height - margin)
        
        # Losowa wartość prędkości
        text = np.random.choice(speed_values)
        
        # Rysowanie okręgu (czerwony wypełniony)
        cv2.circle(image, (x, y), r, (0, 0, 255), -1)
        cv2.circle(image, (x, y), r, (255, 255, 255), 3)  # Biała obwódka
    
    # Dodanie szumu i rozmycia (symulacja warunków rzeczywistych)
    noise = np.random.normal(0, 15, image.shape).astype(np.uint8)
    image = cv2.add(image, noise)
    image = cv2.GaussianBlur(image, (5, 5), 1.5)
    
    return image

