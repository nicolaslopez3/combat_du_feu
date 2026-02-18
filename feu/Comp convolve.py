from scipy import signal
import numpy as np
import time
import matplotlib.pyplot as plt

image = np.array([[1, 2, 3],
                  [4, 5, 6],
                  [7, 8, 9]])
kernel = np.array([[0, 1, 0],
                   [1, -4, 1],
                   [0, 1, 0]])


def conv_2d_manuelle(image, kernel):
    ih, iw = image.shape
    kh, kw = kernel.shape

    res = np.zeros((ih, iw))

    for y in range(ih):
        for x in range(iw):
            s = 0
            for j in range(-kh//2+1, kh//2+1):
                for i in range(-kw // 2+1, kw // 2+1):
                    if 0<=y+j<ih and 0<=x+i<iw:
                        s+=image[y+j, x+i]*kernel[kh//2+j, kw//2+i]
            res[y, x] = s

    return res


res = conv_2d_manuelle(image, kernel)
res_2d_conv = signal.convolve2d(image, kernel, mode='same')

N = [20, 30, 40, 50, 60, 70, 80, 90, 100]


def compare(k):
    kernel = np.ones((k, k))
    time_manuel = []
    time_np = []
    frac = []

    for n in N:
        image = np.ones((n, n))

        start = time.time()
        conv_2d_manuelle(image, kernel)
        end = time.time()
        delay_manual = end-start
        time_manuel.append(delay_manual)

        start = time.time()
        signal.convolve2d(image, kernel, mode="same")
        end = time.time()
        delay_np = end-start
        time_np.append(delay_np)

        if delay_np == 0:
            frac.append(0)
        else:
            frac.append(delay_manual/delay_np)

    plt.plot(N, time_manuel, label="convolution manuelle")
    plt.plot(N, time_np, label="convolution numpy")
    #plt.plot(N, frac)
    plt.legend()
    plt.xlabel("taille de la matrice")
    plt.ylabel("temps d'exécution")
    plt.grid()
    plt.show()


compare(9)


