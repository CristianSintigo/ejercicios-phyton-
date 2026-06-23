import tkinter as tk
import customtkinter as ctk
from datetime import datetime
import threading
import requests

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


class RastreadorCripto(ctk.CTk):
    API = "https://api.coingecko.com/api/v3/simple/price"
    MONEDAS = {"Bitcoin": "bitcoin", "Ethereum": "ethereum",
               "Solana": "solana", "Cardano": "cardano", "Dogecoin": "dogecoin"}

    def __init__(self):
        super().__init__()
        self.title("₿ Rastreador de Criptomonedas")
        self.geometry("500x750")  # Aumentamos el alto para que quepa el gráfico

        # --- DICCIONARIO PARA EL HISTORIAL DE PRECIOS ---
        # Guardará una lista de precios por cada moneda seleccionada
        self.historiales = {moneda: [] for moneda in self.MONEDAS}
        self.max_puntos_grafico = 10  # Cuántos puntos guardar en pantalla

        ctk.CTkLabel(self, text="₿ Precios en Tiempo Real (USD)",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(pady=20)

        # Cuando cambies de moneda, se limpia el lienzo y se redibuja su historial
        self.selector = ctk.CTkComboBox(self, values=list(self.MONEDAS),
                                        width=300, height=40,
                                        command=lambda _: self.cambiar_moneda())
        self.selector.set("Bitcoin")
        self.selector.pack(pady=10)

        self.precio = ctk.CTkLabel(self, text="$ ---",
                                   font=ctk.CTkFont(size=46, weight="bold"),
                                   text_color="#4ade80")
        self.precio.pack(pady=15)

        self.cambio = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=18))
        self.cambio.pack(pady=5)

        self.hora = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12),
                                 text_color="gray")
        self.hora.pack(pady=5)

        # --- BONUS: CANVAS PARA EL GRÁFICO ---
        ctk.CTkLabel(self, text="Historial de Tendencia (Últimos 10 cambios)", 
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="gray").pack(pady=(10, 5))
        
        self.canvas = ctk.CTkCanvas(self, width=420, height=180, bg="#1e1e2e", 
                                    highlightthickness=1, highlightbackground="#2e2e3e")
        self.canvas.pack(pady=10)

        ctk.CTkButton(self, text="🔄 Actualizar Ahora", width=200, height=40,
                      command=self.consultar).pack(pady=20)

        # Primera consulta manual
        self.consultar()
        
        # Iniciar el bucle de actualización automática de 30 segundos
        self.actualizacion_automatica()

    def cambiar_moneda(self):
        """Al cambiar de moneda, actualiza el precio y redibuja de inmediato."""
        self.consultar()

    def actualizacion_automatica(self):
        """Ejecuta una consulta en segundo plano cada 30 segundos usando .after"""
        self.consultar()
        # 30000 milisegundos = 30 segundos
        self.after(30000, self.actualizacion_automatica)

    def consultar(self):
        self.precio.configure(text="Cargando...")
        threading.Thread(target=self._descargar, daemon=True).start()

    def _descargar(self):
        moneda_seleccionada = self.selector.get()
        moneda = self.MONEDAS[moneda_seleccionada]
        parametros = {"ids": moneda, "vs_currencies": "usd",
                      "include_24hr_change": "true"}
        try:
            datos = requests.get(self.API, params=parametros, timeout=10).json()
            precio = datos[moneda]["usd"]
            cambio = datos[moneda]["usd_24h_change"]
            
            # Guardamos el precio en la lista específica de esa moneda
            historial = self.historiales[moneda_seleccionada]
            historial.append(precio)
            if len(historial) > self.max_puntos_grafico:
                historial.pop(0) # Mantener solo los últimos 10
                
            self.after(0, lambda: self._mostrar(precio, cambio, historial))
        except Exception:
            self.after(0, self._error)

    def _mostrar(self, precio, cambio, historial):
        # Moneda local en El Salvador: USD ($)
        self.precio.configure(text=f"${precio:,.2f}")
        if cambio >= 0:
            self.cambio.configure(text=f"▲ +{cambio:.2f}% (24h)", text_color="#4ade80")
        else:
            self.cambio.configure(text=f"▼ {cambio:.2f}% (24h)", text_color="#ff2d78")
        self.hora.configure(text=f"Actualizado: {datetime.now():%H:%M:%S}")
        
        # Redibujar la tendencia en el canvas
        self.dibujar_grafico(historial)

    def dibujar_grafico(self, historial):
        """Dibuja de forma dinámica la línea de tendencia en el Canvas."""
        self.canvas.delete("all")
        
        if len(historial) < 2:
            # No hay suficientes puntos para trazar una línea todavía
            self.canvas.create_text(210, 90, text="Esperando más datos...", fill="gray", font=("Segoe UI", 12))
            return

        ancho_canvas = 420
        alto_canvas = 180
        margen = 20
        
        # Encontrar los valores máximos y mínimos para escalar correctamente el gráfico
        min_val = min(historial)
        max_val = max(historial)
        rango = max_val - min_val
        if rango == 0: rango = 1 # Evitar división por cero si el precio no varía

        # Calcular coordenadas X e Y de cada punto
        puntos = []
        for i, val in enumerate(historial):
            # Repartir los puntos horizontalmente en el canvas
            x = margen + (i * (ancho_canvas - 2 * margen) / (len(historial) - 1))
            # Escalar el precio verticalmente de forma proporcional
            y = (alto_canvas - margen) - ((val - min_val) * (alto_canvas - 2 * margen) / rango)
            puntos.append((x, y))

        # Dibujar líneas de cuadrícula horizontales de fondo
        self.canvas.create_line(margen, alto_canvas // 2, ancho_canvas - margen, alto_canvas // 2, fill="#2e2e3e", dash=(4, 2))

        # Trazar la línea conectando los puntos del historial
        for i in range(len(puntos) - 1):
            x1, y1 = puntos[i]
            x2, y2 = puntos[i+1]
            
            # El color cambia a verde o rojo según la tendencia del último movimiento
            color_linea = "#4ade80" if historial[-1] >= historial[-2] else "#ff2d78"
            
            self.canvas.create_line(x1, y1, x2, y2, fill=color_linea, width=3)
            # Dibujar un pequeño nodo/círculo en cada registro
            self.canvas.create_oval(x1-3, y1-3, x1+3, y1+3, fill="#ffffff", outline="")
            
        # Dibujar el nodo final
        self.canvas.create_oval(puntos[-1][0]-4, puntos[-1][1]-4, puntos[-1][0]+4, puntos[-1][1]+4, fill="#a78bfa", outline="")

    def _error(self):
        self.precio.configure(text="Error ❌")
        self.cambio.configure(text="Revisa tu conexión a internet", text_color="#ff2d78")


if __name__ == "__main__":
    app = RastreadorCripto()
    app.mainloop()