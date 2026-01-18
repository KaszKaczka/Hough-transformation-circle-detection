import numpy as np
from preprocessing import convolve_2d


def edge_detection(image, threshold=128):
    """
    Wykrywanie krawędzi za pomocą Laplaciana Gaussa i operatora Sobela
    """
    # Filtr Laplaciana (wykrywanie drugiej pochodnej)
    laplacian = np.array([[1, 1, 1], 
                          [1, -8, 1], 
                          [1, 1, 1]])
    
    # Operator Sobela (wykrywanie gradientu w orientacji pionowej)
    sobel = np.array([[-1, 0, 1], 
                     [-2, 0, 2], 
                     [-1, 0, 1]])
    
    # Obliczanie gradientu poziomego (wykrywa krawędzie pionowe)
    G_x = convolve_2d(image, sobel)
    
    # Obliczanie gradientu pionowego (wykrywa krawędzie poziome)
    # Transpozycja i odbicie lustrzane konwertują operator poziomy na pionowy
    G_y = convolve_2d(image, np.fliplr(sobel).transpose())
    
    # Obliczanie wielkości gradientu (siła krawędzi)
    G = np.power((G_x * G_x + G_y * G_y), 0.5)
    
    # Usunięcie słabych krawędzi (poniżej progu)
    G[G < threshold] = 0
    
    # Konwolucja Laplaciana
    L = convolve_2d(image, laplacian)
    (M, N) = L.shape
    
    # Wykrywanie przejść przez zero
    # Tworzenie tymczasowego obrazu z paddingiem
    temp = np.zeros((M + 2, N + 2))
    temp[1:-1, 1:-1] = L
    result = np.zeros((M, N))
    
    # Przeszukiwanie przejść przez zero
    for i in range(1, M + 1):
        for j in range(1, N + 1):
            if temp[i, j] < 0:  # Szukanie piksela ujemnego
                # Sprawdzanie wszystkich 8 sąsiadów
                for x, y in [(-1, -1), (-1, 0), (-1, 1), (0, -1), 
                             (0, 1), (1, -1), (1, 0), (1, 1)]:
                    if temp[i + x, j + y] > 0:  # Sąsiad dodatni
                        # Wykryto przejście przez zero - to jest krawędź
                        result[i - 1, j - 1] = 1
    
    # Kombinacja przejść przez zero z gradientem
    # Krawędź musi być zarówno w przejściu przez zero jak i mieć silny gradient
    edge_image = np.array(np.logical_and(result, G > 0), dtype=np.uint8) * 255
    return edge_image

