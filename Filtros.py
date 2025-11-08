import numpy as np
from scipy import signal

class FiltroSallenKey:
    """
    Clase para diseño y análisis de un filtro Sallen-Key pasabajos (configuración estándar).
    Unidades internas: R [ohm], C [farad], f [Hz].
    """
    def __init__(self, F=None, m=None, n=None, R1=None):
        self.F = F          # Frecuencia de corte deseada (Hz)
        self.m = m          # Relación R1/R2
        self.n = n          # Relación C2/C1
        self.R1 = R1        
        self.R2 = None
        self.C1 = None
        self.C2 = None
        self.Q = None
        self.fc_teorica = None
        self.Q_teorica = None

        # -----------------------
        # Listas comerciales
        self.lista_m = [
            0.01, 0.012, 0.015, 0.018, 0.022, 0.026, 0.032, 0.038,
            0.046, 0.056, 0.068, 0.082, 0.1, 0.121, 0.147, 0.178, 0.215,
            0.261, 0.316, 0.383, 0.464, 0.562, 0.681, 0.825, 1.000]
        
        self.lista_n = [
            1.00, 1.21, 1.47, 1.78, 2.16, 2.62, 3.17, 3.84, 4.65, 5.62, 6.81, 8.25,
            10, 12.11, 14.68, 17.78, 21.54, 26.2, 31.69, 38.31, 46.42, 56.23, 68.13, 82.54,
            100, 121.15, 146.78, 177.83, 215.44, 261.02, 316.23, 383.12, 464.16, 562.34, 681.3, 825.4]

        self.lista_R = [
            100, 120, 150, 180, 220, 270, 330, 390, 470, 560, 680, 820,
            1000, 1200, 1500, 1800, 2200, 2700, 3300, 3900, 4700, 5600, 6800, 8200,
            10000, 12000, 15000, 18000, 22000, 27000, 33000, 39000, 47000, 56000, 68000, 82000,
            100000, 120000, 150000, 180000, 220000, 270000, 330000, 390000, 470000, 560000, 680000, 820000] # Ω
        
        self.lista_C = np.float64([
            0.22, 0.27, 0.33, 0.39, 0.47, 0.56, 0.68, 0.82,
            1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2,
            10.0, 12.0, 15.0, 18.0, 22.0, 27.0, 33.0, 39.0, 47.0, 56.0, 68.0, 82.0,
            100.0, 120.0, 150.0, 180.0, 220.0, 270.0, 330.0, 390.0, 470.0, 560.0, 680.0, 820.0,
            1000.0])*1e-9  # F

    # -------------------------
    # VALIDACIONES INTERNAS
    # -------------------------
    def _validar_parametros_diseno(self):
        if self.F is None or self.F <= 0:
            raise ValueError("La frecuencia de corte debe ser un valor positivo.")
        if self.m is None or self.m <= 0:
            raise ValueError("El valor de m debe ser positivo.")
        if self.n is None or self.n <= 0:
            raise ValueError("El valor de n debe ser positivo.")
        if self.R1 is None or self.R1 <= 0:
            raise ValueError("El valor de R1 debe ser positivo.")

    def _validar_valores_comerciales(self, R1c, R2c, C1c, C2c):
        if R1c <= 0 or R2c <= 0 or C1c <= 0 or C2c <= 0:
            raise ValueError("Todos los valores comerciales deben ser positivos.")

    # -------------------------
    # DISEÑO TEÓRICO
    # -------------------------
    def disenar(self):
        """
        Calcula R2, C1, C2 y Q teóricos a partir de los parámetros de entrada.
        Devuelve valores en SI (R en ohm, C en F, Q adimensional).
        """
        self._validar_parametros_diseno()

        self.R2 = self.R1 / self.m
        self.C1 = 1 / (2 * np.pi * self.F * self.R2 * np.sqrt(self.m * self.n))
        self.C2 = self.C1 * self.n
        self.Q = np.sqrt(self.m * self.n) / (self.m + 1)

        self.fc_teorica = self.F
        self.Q_teorica = self.Q

        return {
            "R2_ohm": self.R2,
            "C1_F": self.C1,
            "C2_F": self.C2,
            "Q": self.Q
        }

    # -------------------------
    # CÁLCULO CON VALORES COMERCIALES
    # -------------------------
    def comprobar(self, R1c, R2c, C1c, C2c):
        """
        Calcula Fc y Q con valores comerciales (entradas en ohm y farad)
        y devuelve también los errores porcentuales relativos al diseño teórico.
        """
        self._validar_valores_comerciales(R1c, R2c, C1c, C2c)

        fc_calc = 1 / (2 * np.pi * np.sqrt(R1c * R2c * C1c * C2c)) # frecuencia de corte calculada para los valores comerciales
        Q_calc = np.sqrt(R1c * R2c * C1c * C2c) / (C1c*(R1c + R2c)) # Q calculado con valores comerciales

        err_fc = ((fc_calc - self.fc_teorica) / self.fc_teorica) * 100 if self.fc_teorica else None
        err_Q = ((Q_calc - self.Q_teorica) / self.Q_teorica) * 100 if self.Q_teorica else None

        return {
            "Fc_Hz": fc_calc,
            "Q": Q_calc,
            "Error_Fc_%": err_fc,
            "Error_Q_%": err_Q
        }

    # -------------------------
    # FUNCIÓN DE AYUDA PARA LISTAS COMERCIALES
    # -------------------------
    @staticmethod
    def valor_comercial_mas_cercano(valor, lista):
        """Devuelve el valor más cercano de una lista comercial."""
        # Acepta listas numpy o python; devuelve mismo tipo de valor (float/int)
        return min(lista, key=lambda x: abs(x - valor))

    # -------------------------
    # RESPUESTA EN FRECUENCIA
    # -------------------------
    def respuesta_frecuencia(self, R1, R2, C1, C2, fmin=10, fmax=100000, puntos=1000, graficar=True):
        """
        Calcula la respuesta en frecuencia del filtro Sallen-Key (analógico).
        Entradas: R en ohm, C en farad.
        Retorna: (freqs_hz, mag_db)
        Si graficar==True, también muestra una figura (no usada por la GUI embebida).
        """
        K = 1 #Ganancia unitaria
        a0 = R1 * R2 * C1 * C2
        a1 = R1 * C1 + R2 * C1 + (R1*C2*(1-K))
        a2 = 1

        num = [K]
        den = [a0, a1, a2]

        # Frecuencias en Hz y en rad/s
        freqs_hz = np.logspace(np.log10(fmin), np.log10(fmax), puntos)
        w = freqs_hz * 2.0 * np.pi
       
        #h = signal.TransferFunction(num, den)
        # --- Cálculo de la Respuesta en Frecuencia ---
        w_out, h = signal.freqresp((num, den), w)
        magdB = 20.0 * np.log10(np.abs(h))

        if graficar:
            import matplotlib.pyplot as plt
            from matplotlib.ticker import EngFormatter
            # --- Graficación y Ajustes ---
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.semilogx(freqs_hz, magdB)
            ax.set_title('Respuesta en Frecuencia del Filtro Sallen-Key Pasa Bajos')
            ax.set_xlabel('Frecuencia')
            ax.set_ylabel('Magnitud (dB)')
            ax.grid(which='both', linestyle='--', linewidth=0.5)
            # frecuencia teórica (estimada por fórmula)
            try:
                fc = 1.0 / (2.0 * np.pi * np.sqrt(R1 * R2 * C1 * C2))
                ax.axvline(fc, color='green', linestyle='--', label=f'Fc ≈ {fc:.0f} Hz')
                ax.axhline(-3, color='r', linestyle=':', label='-3 dB')
                ax.legend()
            except Exception:
                pass
            formatter = EngFormatter(unit='Hz')
            ax.xaxis.set_major_formatter(formatter)
            plt.tight_layout()
            plt.show()

        return freqs_hz, magdB

