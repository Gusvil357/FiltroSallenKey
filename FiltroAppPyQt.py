import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QLineEdit, QComboBox, QPushButton, QFrame, QMessageBox, QListWidget,
    QListWidgetItem)
from PyQt5.QtCore import Qt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.ticker import EngFormatter
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar

from Filtros import FiltroSallenKey


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Filtro Sallen-Key (PyQt5)")
        self.resize(1200, 700)
        self.hay_grafico = False

        # Backend
        self.filtro = FiltroSallenKey()
        self.diseños_guardados = []

        # UI
        self._build_ui()
        self._set_initial_states()

    def _build_ui(self):
        main_layout = QHBoxLayout(self)

        # ----------------- columna izquierda -----------------
        left_frame = QFrame()
        left_layout = QVBoxLayout(left_frame)

        # ---- Diseño Teórico ----
        group_diseno = QGroupBox("1) Diseño Teórico")
        layout_diseno = QVBoxLayout()

        # R1
        row = QHBoxLayout()
        row.addWidget(QLabel("R1 [Ω]:"))
        self.entry_R1 = QLineEdit()
        self.entry_R1.setText("10000")
        row.addWidget(self.entry_R1)
        layout_diseno.addLayout(row)

        # Fc
        row = QHBoxLayout()
        row.addWidget(QLabel("Fc [Hz]:"))
        self.entry_fc = QLineEdit()
        self.entry_fc.setText("1000")
        row.addWidget(self.entry_fc)
        layout_diseno.addLayout(row)

        # m, n
        row = QHBoxLayout()
        row.addWidget(QLabel("m:"))
        self.combo_m = QComboBox()
        self.combo_m.addItems([str(v) for v in self.filtro.lista_m])
        self.combo_m.setCurrentText(str(self.filtro.lista_m[-1]))
        row.addWidget(self.combo_m)

        row.addWidget(QLabel("n:"))
        self.combo_n = QComboBox()
        self.combo_n.addItems([str(v) for v in self.filtro.lista_n])
        self.combo_n.setCurrentText(str(self.filtro.lista_n[0]))
        row.addWidget(self.combo_n)
        layout_diseno.addLayout(row)

        # Botón calcular
        self.btn_calcular = QPushButton("Calcular diseño")
        self.btn_calcular.clicked.connect(self.calcular_diseno)
        layout_diseno.addWidget(self.btn_calcular)

        #Tooltips
        self.entry_R1.setToolTip("R1 en Ω (Número positivo)")
        self.entry_fc.setToolTip("Frecuencia de corte deseada en Hz (número positivo)")
        self.combo_m.setToolTip("Relación m = R1 / R2")
        self.combo_n.setToolTip("Relación n = C2 / C1")
        self.btn_calcular.setToolTip("Calcula componentes teóricos y sugiere valores comerciales. \nSe deben completar todos los campos antes.")

        # Salidas teóricas
        self.label_R2_teo = QLabel("R2: --")
        self.label_C1_teo = QLabel("C1: --")
        self.label_C2_teo = QLabel("C2: --")
        self.label_Q_teo = QLabel("Q: --")
        layout_diseno.addWidget(self.label_R2_teo)
        layout_diseno.addWidget(self.label_C1_teo)
        layout_diseno.addWidget(self.label_C2_teo)
        layout_diseno.addWidget(self.label_Q_teo)

        group_diseno.setLayout(layout_diseno)
        left_layout.addWidget(group_diseno)

        # ---- Comprobación ----
        group_comp = QGroupBox("2) Comprobación con valores comerciales")
        layout_comp = QVBoxLayout()

        # R1c
        row = QHBoxLayout()
        row.addWidget(QLabel("R1 [Ω]:"))
        self.combo_R1c = QComboBox()
        self.combo_R1c.addItems([str(int(v)) for v in self.filtro.lista_R])
        row.addWidget(self.combo_R1c)
        layout_comp.addLayout(row)

        # R2c
        row = QHBoxLayout()
        row.addWidget(QLabel("R2 [Ω]:"))
        self.combo_R2c = QComboBox()
        self.combo_R2c.addItems([str(int(v)) for v in self.filtro.lista_R])
        row.addWidget(self.combo_R2c)
        layout_comp.addLayout(row)

        # C1c (nF)
        caps_nF = [f"{v*1e9:.2f}" for v in self.filtro.lista_C]
        row = QHBoxLayout()
        row.addWidget(QLabel("C1 [nF]:"))
        self.combo_C1c = QComboBox()
        self.combo_C1c.addItems(caps_nF)
        row.addWidget(self.combo_C1c)
        layout_comp.addLayout(row)

        # C2c (nF)
        row = QHBoxLayout()
        row.addWidget(QLabel("C2 [nF]:"))
        self.combo_C2c = QComboBox()
        self.combo_C2c.addItems(caps_nF)
        row.addWidget(self.combo_C2c)
        layout_comp.addLayout(row)

        # Botones comprobar / agregar
        row = QHBoxLayout()
        self.btn_comprobar = QPushButton("Comprobar")
        self.btn_comprobar.clicked.connect(self.comprobar)
        row.addWidget(self.btn_comprobar)
        self.btn_agregar = QPushButton("Agregar diseño")
        self.btn_agregar.clicked.connect(self.agregar_diseno)
        row.addWidget(self.btn_agregar)
        layout_comp.addLayout(row)

        #Tool tips
        self.combo_R1c.setToolTip("Valores comerciales disponibles en Ω.")
        self.combo_R2c.setToolTip("Valores comerciales disponibles en Ω.")
        self.combo_C1c.setToolTip("Valores comerciales disponibles en nF.")
        self.combo_C2c.setToolTip("Valores comerciales disponibles en nF.")
        self.btn_comprobar.setToolTip("Calcular Fc y Q reales usando valores comerciales seleccionados. \nSe deben completar todos los campos antes.")
        self.btn_agregar.setToolTip("Agregar este diseño a la lista para graficar. \nSe debe comprobar antes.")

        # resultados comprobación
        self.label_fc_comp = QLabel("Fc: --")
        self.label_Q_comp = QLabel("Q: --")
        layout_comp.addWidget(self.label_fc_comp)
        layout_comp.addWidget(self.label_Q_comp)

        group_comp.setLayout(layout_comp)
        left_layout.addWidget(group_comp)

        left_layout.addStretch()
        main_layout.addWidget(left_frame, stretch=3)

        # ----------------- columna derecha -----------------
        right_frame = QFrame()
        right_layout = QVBoxLayout(right_frame)

        # Gráfico
        self.fig = Figure(figsize=(6, 5))
        self.ax = self.fig.add_subplot(111)
        self.ax.set_title("Respuesta en Frecuencia")
        self.ax.set_xlabel("Frecuencia [Hz]")
        self.ax.set_ylabel("Magnitud [dB]")
        self.ax.grid(True, which="both", ls="--", lw=0.5)
        self.ax.xaxis.set_major_formatter(EngFormatter(unit="Hz"))

        self.canvas = FigureCanvas(self.fig)
        right_layout.addWidget(self.canvas)

        # Toolbar interactiva de matplotlib
        self.toolbar = NavigationToolbar(self.canvas, self)
        right_layout.addWidget(self.toolbar)

        # Lista de diseños guardados (QListWidget con items checkables)
        self.list_widget = QListWidget()
        right_layout.addWidget(self.list_widget)

        # Botones de control de la lista / graficado
        row = QHBoxLayout()
        self.btn_graficar_sel = QPushButton("Graficar seleccionados")
        self.btn_graficar_sel.clicked.connect(self.graficar_seleccionados)
        row.addWidget(self.btn_graficar_sel)

        self.btn_eliminar_sel = QPushButton("Eliminar seleccionados")
        self.btn_eliminar_sel.clicked.connect(self.eliminar_seleccionados)
        row.addWidget(self.btn_eliminar_sel)

        self.btn_limpiar_todos = QPushButton("Limpiar todos")
        self.btn_limpiar_todos.clicked.connect(self.limpiar_todos)
        row.addWidget(self.btn_limpiar_todos)

        right_layout.addLayout(row)

        right_layout.addStretch()
        main_layout.addWidget(right_frame, stretch=5)

    # ---------------------------
    # Validaciones (Diseño / Comprobación)
    # ---------------------------
    def validar_diseno_inputs(self):
        try:
            R1 = float(self.entry_R1.text())
            if R1 <= 0:
                raise ValueError
        except Exception:
            QMessageBox.critical(self, "Error de entrada", "R1 debe ser un número positivo.")
            return None

        try:
            fc = float(self.entry_fc.text())
            if fc <= 0:
                raise ValueError
        except Exception:
            QMessageBox.critical(self, "Error de entrada", "Fc debe ser un número positivo.")
            return None

        if not self.combo_m.currentText():
            QMessageBox.critical(self, "Error de entrada", "Debes seleccionar un valor de m.")
            return None

        if not self.combo_n.currentText():
            QMessageBox.critical(self, "Error de entrada", "Debes seleccionar un valor de n.")
            return None

        return R1, fc, float(self.combo_m.currentText()), float(self.combo_n.currentText())

    def validar_comprobacion_inputs(self):
        if not self.combo_R1c.currentText() or not self.combo_R2c.currentText() or not self.combo_C1c.currentText() or not self.combo_C2c.currentText():
            QMessageBox.critical(self, "Error de entrada", "Debes seleccionar valores comerciales para todos los componentes.")
            return None
        try:
            R1c = float(self.combo_R1c.currentText())
            R2c = float(self.combo_R2c.currentText())
            C1c = float(self.combo_C1c.currentText()) * 1e-9
            C2c = float(self.combo_C2c.currentText()) * 1e-9
        except Exception:
            QMessageBox.critical(self, "Error de entrada", "Valores comerciales no válidos.")
            return None
        return R1c, R2c, C1c, C2c

    # ---------------------------
    # Callbacks
    # ---------------------------
    def calcular_diseno(self):
        vals = self.validar_diseno_inputs()
        if vals is None:
            return
        R1, fc, m, n = vals

        try:
            resultados = self.filtro.disenar() if (
                self.filtro.R1 == R1 and self.filtro.F == fc and self.filtro.m == m and self.filtro.n == n
            ) else None

            if resultados is None:
                self.filtro.R1 = R1
                self.filtro.F = fc
                self.filtro.m = m
                self.filtro.n = n
                resultados = self.filtro.disenar()
        except Exception as e:
            QMessageBox.critical(self, "Error en cálculo", str(e))
            return

        # mostrar resultados
        self.label_R2_teo.setText(f"R2: {resultados['R2_ohm']:.0f} Ω")
        self.label_C1_teo.setText(f"C1: {resultados['C1_F']*1e9:.2f} nF")
        self.label_C2_teo.setText(f"C2: {resultados['C2_F']*1e9:.2f} nF")
        self.label_Q_teo.setText(f"Q: {resultados['Q']:.4f}")

        # AUTOSLECCIÓN valores comerciales
        try:
            R1_sel = self.filtro.valor_comercial_mas_cercano(R1, self.filtro.lista_R)
            R2_sel = self.filtro.valor_comercial_mas_cercano(resultados["R2_ohm"], self.filtro.lista_R)
            C1_sel = self.filtro.valor_comercial_mas_cercano(resultados["C1_F"], self.filtro.lista_C)
            C2_sel = self.filtro.valor_comercial_mas_cercano(resultados["C2_F"], self.filtro.lista_C)

            self.combo_R1c.setCurrentText(str(int(R1_sel)))
            self.combo_R2c.setCurrentText(str(int(R2_sel)))
            self.combo_C1c.setCurrentText(f"{C1_sel*1e9:.2f}")
            self.combo_C2c.setCurrentText(f"{C2_sel*1e9:.2f}")
        except Exception:
            # fallback silencioso
            pass

        # habilitar comprobación
        self.btn_comprobar.setEnabled(True)

    def comprobar(self):
        vals = self.validar_comprobacion_inputs()
        if vals is None:
            return
        R1c, R2c, C1c, C2c = vals

        try:
            resultados = self.filtro.comprobar(R1c, R2c, C1c, C2c)
        except Exception as e:
            QMessageBox.critical(self, "Error en comprobación", str(e))
            return

        self.label_fc_comp.setText(f"Fc: {resultados['Fc_Hz']:.2f} Hz ({resultados['Error_Fc_%']:.2f}%)")
        self.label_Q_comp.setText(f"Q: {resultados['Q']:.4f} ({resultados['Error_Q_%']:.2f}%)")

        self.ultima_comprobacion = {
            "R1": R1c, "R2": R2c, "C1": C1c, "C2": C2c,
            "Fc": resultados["Fc_Hz"], "Q": resultados["Q"]
        }

        self.btn_agregar.setEnabled(True)

    def agregar_diseno(self):
        if not hasattr(self, "ultima_comprobacion"):
            QMessageBox.critical(self, "Error", "Primero debe comprobar antes de agregar un diseño.")
            return

        # Validar que los valores actuales de los combos coincidan con la última comprobación
        vals_actuales = self.validar_comprobacion_inputs()
        if vals_actuales is None:
            return

        R1c, R2c, C1c, C2c = vals_actuales
        ult = self.ultima_comprobacion
        if not (R1c == ult["R1"] and R2c == ult["R2"] and abs(C1c - ult["C1"]) < 1e-12 and abs(C2c - ult["C2"]) < 1e-12):
            QMessageBox.warning(self, "Valores cambiados",
                                "Los valores actuales no coinciden con la última comprobación.\n"
                                "Por favor, presione 'Comprobar' antes de agregar.")
            return

        # Agregar el diseño
        d = self.ultima_comprobacion.copy()
        label = f"Diseño {len(self.diseños_guardados)+1}"
        d["label"] = label
        self.diseños_guardados.append(d)

        # Agregar item checkable
        text = f"{label}: Fc≈{d['Fc']:.0f} Hz, Q≈{d['Q']:.2f}"
        item = QListWidgetItem(text)
        item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
        item.setCheckState(Qt.Checked)
        self.list_widget.addItem(item)

        self._update_buttons_state()
        QMessageBox.information(self, "Diseño agregado", f"{label} agregado a la lista.")

    # ---------------------------
    # Graficado y gestión de diseños
    # ---------------------------
    def graficar_seleccionados(self):
        seleccionados = []
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.checkState() == Qt.Checked:
                seleccionados.append(i)

        if not seleccionados:
            QMessageBox.critical(self, "Error", "Seleccione al menos un diseño para graficar.")
            return

        self.ax.clear()
        self.ax.set_title("Respuesta en Frecuencia")
        self.ax.set_xlabel("Frecuencia [Hz]")
        self.ax.set_ylabel("Magnitud [dB]")
        self.ax.grid(True, which="both", ls="--", lw=0.5)

        for i in seleccionados:
            d = self.diseños_guardados[i]
            freqs, mag_db = self.filtro.respuesta_frecuencia(d["R1"], d["R2"], d["C1"], d["C2"], graficar=False)
            self.ax.semilogx(freqs, mag_db, label=f'{d["label"]} (Fc≈{d["Fc"]:.0f} Hz, Q≈{d["Q"]:.2f})')

        if len(seleccionados) > 1:
            self.ax.legend()

        self.ax.xaxis.set_major_formatter(EngFormatter(unit="Hz"))
        self.hay_grafico = True
        self.canvas.draw()

    def eliminar_seleccionados(self):
        changed = False
        # recorrer en reversa para eliminar sin desajustar índices
        for i in range(self.list_widget.count()-1, -1, -1):
            item = self.list_widget.item(i)
            if item.checkState() == Qt.Checked:
                changed = True
                self.list_widget.takeItem(i)
                self.diseños_guardados.pop(i)

        if changed:
            #self.hay_grafico = False  # Se limpia el fla
            self._refresh_graph_after_change() 

    def limpiar_todos(self):
        self.list_widget.clear()
        self.diseños_guardados.clear()
        self._refresh_graph_after_change()
        self.hay_grafico = False  # Se limpia el flag   


    def _refresh_graph_after_change(self):
        if not self.hay_grafico:
            return  # Si no había gráfico, no hacemos nada
        # Redibuja la gráfica con lo que quede
        self.ax.clear()
        self.ax.set_title("Respuesta en Frecuencia")
        self.ax.set_xlabel("Frecuencia [Hz]")
        self.ax.set_ylabel("Magnitud [dB]")
        self.ax.grid(True, which="both", ls="--", lw=0.5)

        for d in self.diseños_guardados:
            freqs, mag_db = self.filtro.respuesta_frecuencia(d["R1"], d["R2"], d["C1"], d["C2"], graficar=False)
            self.ax.semilogx(freqs, mag_db, label=f'{d["label"]} (Fc≈{d["Fc"]:.0f} Hz, Q≈{d["Q"]:.2f})')

        if len(self.diseños_guardados) > 1:
            self.ax.legend()

        self.ax.xaxis.set_major_formatter(EngFormatter(unit="Hz"))
        self.canvas.draw()
        self._update_buttons_state()

    # ---------------------------
    # Estados / botones
    # ---------------------------
    def _set_initial_states(self):
        self.btn_comprobar.setEnabled(False)
        self.btn_agregar.setEnabled(False)
        self.btn_graficar_sel.setEnabled(False)
        self.btn_eliminar_sel.setEnabled(False)
        self.btn_limpiar_todos.setEnabled(False)

    def _update_buttons_state(self):
        if not self.diseños_guardados:
            self.btn_graficar_sel.setEnabled(False)
            self.btn_eliminar_sel.setEnabled(False)
            self.btn_limpiar_todos.setEnabled(False)
        else:
            self.btn_graficar_sel.setEnabled(True)
            self.btn_eliminar_sel.setEnabled(True)
            self.btn_limpiar_todos.setEnabled(True)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
