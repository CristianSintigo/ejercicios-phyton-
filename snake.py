import tkinter as tk
import random


class JuegoSnake:
    ANCHO, ALTO, CELDA = 600, 400, 20
    VELOCIDAD_INICIAL = 110  # Velocidad base en milisegundos

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("🐍 La Serpiente")
        self.ventana.resizable(False, False)
        self.ventana.configure(bg="#06060c")

        # Contenedor para los elementos del juego
        self.inicializar_juego()

        # Controles con las flechas del teclado
        for tecla in ("Left", "Right", "Up", "Down"):
            self.ventana.bind(f"<{tecla}>",
                              lambda e, t=tecla: self.girar(t))

        self.actualizar()

    def inicializar_juego(self):
        """Configura o restablece el estado inicial de las variables y la interfaz."""
        self.puntaje = 0
        self.direccion = "Right"
        self.velocidad_actual = self.VELOCIDAD_INICIAL
        self.serpiente = [(100, 100), (80, 100), (60, 100)]
        self.comida = self.nueva_comida()

        # Si ya existen los widgets, no los volvemos a crear, solo los limpiamos
        if hasattr(self, 'marcador'):
            self.marcador.config(text="Puntaje: 0")
            if hasattr(self, 'btn_reiniciar'):
                self.btn_reiniciar.destroy()  # Elimina el botón si existía
        else:
            # Creación inicial de widgets
            self.marcador = tk.Label(self.ventana, text="Puntaje: 0",
                                     font=("Consolas", 20, "bold"),
                                     bg="#06060c", fg="#4ade80")
            self.marcador.pack(pady=5)

            self.lienzo = tk.Canvas(self.ventana, width=self.ANCHO, height=self.ALTO,
                                    bg="#06060c", highlightthickness=0)
            self.lienzo.pack()

    def nueva_comida(self):
        x = random.randint(0, (self.ANCHO - self.CELDA) // self.CELDA) * self.CELDA
        y = random.randint(0, (self.ALTO - self.CELDA) // self.CELDA) * self.CELDA
        return (x, y)

    def girar(self, nueva):
        opuestos = {"Left": "Right", "Right": "Left", "Up": "Down", "Down": "Up"}
        if nueva != opuestos[self.direccion]:        # no puede ir hacia atrás
            self.direccion = nueva

    def mover(self):
        x, y = self.serpiente[0]
        if   self.direccion == "Right": x += self.CELDA
        elif self.direccion == "Left":  x -= self.CELDA
        elif self.direccion == "Up":    y -= self.CELDA
        elif self.direccion == "Down":  y += self.CELDA

        cabeza = (x, y)
        self.serpiente.insert(0, cabeza)

        if cabeza == self.comida:                    # comió: crece y suma
            self.puntaje += 10
            self.marcador.config(text=f"Puntaje: {self.puntaje}")
            self.comida = self.nueva_comida()
            
            # --- MEJORA: Aceleración cada 50 puntos ---
            if self.puntaje % 50 == 0:
                # Restamos milisegundos para que el bucle vaya más rápido (mínimo 40ms)
                self.velocidad_actual = max(40, self.velocidad_actual - 12)
        else:
            self.serpiente.pop()                     # no comió: avanza

    def hay_choque(self):
        x, y = self.serpiente[0]
        fuera = x < 0 or x >= self.ANCHO or y < 0 or y >= self.ALTO
        se_muerde = self.serpiente[0] in self.serpiente[1:]
        return fuera or se_muerde

    def dibujar(self):
        self.lienzo.delete("all")
        cx, cy = self.comida
        self.lienzo.create_oval(cx, cy, cx + self.CELDA, cy + self.CELDA,
                                fill="#ff2d78", outline="")
        for i, (x, y) in enumerate(self.serpiente):
            color = "#22d3ee" if i == 0 else "#4ade80"   # cabeza distinta
            self.lienzo.create_rectangle(x, y, x + self.CELDA, y + self.CELDA,
                                         fill=color, outline="#06060c")

    def game_over(self):
        self.lienzo.create_text(self.ANCHO // 2, self.ALTO // 2 - 20,
                                text="GAME OVER", fill="#ff2d78",
                                font=("Consolas", 42, "bold"))
        self.lienzo.create_text(self.ANCHO // 2, self.ALTO // 2 + 25,
                                text=f"Puntaje final: {self.puntaje}",
                                fill="#4ade80", font=("Consolas", 18))
        
        # --- MEJORA: Botón de Reiniciar de Tkinter ---
        self.btn_reiniciar = tk.Button(
            self.ventana,
            text="🔄 Reiniciar Juego",
            font=("Consolas", 14, "bold"),
            bg="#22d3ee",
            fg="#06060c",
            activebackground="#4ade80",
            activeforeground="#06060c",
            bd=0,
            padx=15,
            pady=8,
            command=self.reiniciar_partida
        )
        # Se dibuja flotando sobre la parte inferior del lienzo usando pack_forget/pack de forma limpia
        self.btn_reiniciar.pack(pady=10)

    def reiniciar_partida(self):
        """Limpia la pantalla e inicia un nuevo bucle de juego."""
        self.inicializar_juego()
        self.actualizar()

    def actualizar(self):
        if self.hay_choque():
            self.game_over()
            return
        self.mover()
        self.dibujar()
        # Usa la velocidad variable que se reduce cada 50 puntos
        self.ventana.after(self.velocidad_actual, self.actualizar)


if __name__ == "__main__":
    raiz = tk.Tk()
    JuegoSnake(raiz)
    raiz.mainloop()