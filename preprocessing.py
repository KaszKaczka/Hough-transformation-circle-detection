import numpy as np


def convolve_2d(image, mask):
    """
    Wykonuje konwolucję 2D obrazu z maską
    """
    mask = np.asarray(mask, dtype=np.float32)
    (m, n) = mask.shape
    pad_y = int(np.floor(m / 2))  # Padding w osi Y
    pad_x = int(np.floor(n / 2))  # Padding w osi X
    (M, N) = image.shape
    
    # Tworzenie obrazu z paddingiem (wypełnienie wartością 128)
    pad_img = np.ones((M + pad_y * 2, N + pad_x * 2)) * 128
    f_image = np.zeros((M + pad_y * 2, N + pad_x * 2))
    pad_img[pad_y:-pad_y, pad_x:-pad_x] = image
    
    # Wykonanie konwolucji dla każdego piksela
    for y_ind in range(pad_y, M + pad_y):
        for x_ind in range(pad_x, N + pad_x):
            # Wycinek obrazu odpowiadający rozmiarowi maski
            window = pad_img[y_ind - pad_y:y_ind + m - pad_y, 
                           x_ind - pad_x:x_ind + n - pad_x]
            # Suma iloczynów pikseli z maską
            f_image[y_ind, x_ind] = np.sum(window * mask)
    
    # Zwrócenie obrazu bez paddingu
    return f_image[pad_y:-pad_y, pad_x:-pad_x]


def smoothen(image):
    """
    Wygładzanie obrazu za pomocą filtra Gaussa 3x3
    """
    # Filtr Gaussa 3x3 - wartości znormalizowane (suma = 1)
    gaussian = np.array([[1/16., 1/8., 1/16.], 
                         [1/8., 1/4., 1/8.], 
                         [1/16., 1/8., 1/16.]])
    
    # Zastosowanie konwolucji
    smoothed = convolve_2d(image, gaussian)
    
    # Konwersja do typu uint8
    return smoothed.astype(np.uint8)

