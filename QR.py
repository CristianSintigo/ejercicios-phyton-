import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog
from PIL import Image
import qrcode
import io

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class GeneradorQR(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🎨 Generador de Códigos QR Personalizados")
        self.geometry("500x750")  # Ampliado ligeramente para los nuevos controles
        self.imagen_qr = None
        self.ruta_logo = None  # Almacenará la ubicación del logo seleccionado

        ctk.CTkLabel(self, text="Generador de QR de Marca",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(pady=20)
        
        ctk.CTkLabel(self, text="Escribe un texto, enlace o dirección:").pack(pady=5)
        self.entrada = ctk.CTkEntry(self, placeholder_text="https://...",
                                    width=380, height=40)
        self.entrada.pack(pady=5)

        # --- CONTROLES DE PERSONALIZACIÓN ---
        frame_opciones = ctk.CTkFrame(self, fg_color="transparent")
        frame_opciones.pack(pady=10)

        # Selector de Color
        ctk.CTkLabel(frame_opciones, text="Color QR:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.selector_color = ctk.CTkComboBox(frame_opciones, 
                                              values=["Cyan", "Green", "Red", "Yellow", "Orange", "White"],
                                              width=120)
        self.selector_color.set("Cyan")
        self.selector_color.grid(row=0, column=1, padx=10, pady=5)

        # Buscador de Logo
        self.btn_logo = ctk.CTkButton(frame_opciones, text="🖼️ Cargar Logo", width=140, command=self.cargar_logo)
        self.btn_logo.grid(row=0, column=2, padx=10, pady=5)

        # Etiqueta para saber si hay un logo cargado
        self.lbl_status_logo = ctk.CTkLabel(self, text="Sin logo integrado", text_color="gray", font=ctk.CTkFont(size=11))
        self.lbl_status_logo.pack(pady=2)

        # Mapeo de nombres de colores a códigos Hexadecimales
        self.colores_hex = {
            "Cyan": "#22d3ee",
            "Green": "#4ade80",
            "Red": "#f87171",
            "Yellow": "#facc15",
            "Orange": "#fb923c",
            "White": "#ffffff"
        }

        ctk.CTkButton(self, text="⚡ Generar QR Personalizado", width=250, height=40,
                      command=self.generar, fg_color="#2563eb", hover_color="#1d4ed8").pack(pady=10)

        self.vista = ctk.CTkLabel(self, text="Tu código QR aparecerá aquí",
                                  width=270, height=270, fg_color="#11111b")
        self.vista.pack(pady=15)

        self.boton_guardar = ctk.CTkButton(self, text="💾 Guardar imagen",
                                           width=200, state="disabled",
                                           command=self.guardar)
        self.boton_guardar.pack(pady=10)

    def cargar_logo(self):
        """Abre un cuadro de diálogo para seleccionar la imagen del logo."""
        ruta = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp")])
        if ruta:
            self.ruta_logo = ruta
            nombre_archivo = ruta.split("/")[-1]
            self.lbl_status_logo.configure(text=f"Logo listo: {nombre_archivo}", text_color="#4ade80")

    def generar(self):
        texto = self.entrada.get().strip()
        if not texto:
            self.vista.configure(text="⚠️ Escribe algo primero", image=None)
            return

        # Obtenemos el color Hex seleccionado por el usuario
        color_seleccionado = self.colores_hex[self.selector_color.get()]

        # IMPORTANTE: Subimos la corrección de errores a Q (High) para que soporte el logo
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_Q,
            box_size=10,
            border=2
        )
        qr.add_data(texto)
        qr.make(fit=True)
        
        # Generamos la base del QR
        imagen_base = qr.make_image(fill_color=color_seleccionado, back_color="#0d0d18").convert("RGB")

        # --- PROCESO DE INCRUSTACIÓN DEL LOGO ---
        if self.ruta_logo:
            try:
                logo = Image.open(self.ruta_logo)
                
                # Calculamos el tamaño ideal del logo (no debe superar el 20-25% del tamaño del QR)
                ancho_qr, alto_qr = imagen_base.size
                tamaño_logo = ancho_qr // 5  # Un quinto del tamaño total
                
                logo = logo.resize((tamaño_logo, tamaño_logo), Image.Resampling.LANCZOS)
                
                # Encontramos la posición exacta del centro
                pos_x = (ancho_qr - tamaño_logo) // 2
                pos_y = (alto_qr - tamaño_logo) // 2
                
                # Pegamos el logo sobre la matriz del QR
                imagen_base.paste(logo, (pos_x, pos_y))
            except Exception as e:
                self.vista.configure(text=f"Error cargando el logo: {e}", image=None)
                return

        # Guardamos en buffer interno compatible
        buffer = io.BytesIO()
        imagen_base.save(buffer, format="PNG")
        buffer.seek(0)
        self.imagen_qr = Image.open(buffer)

        self.vista.configure(
            image=ctk.CTkImage(self.imagen_qr, size=(270, 270)), text="")
        self.boton_guardar.configure(state="normal")

    def guardar(self):
        if not self.imagen_qr:
            return
        ruta = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("Imagen PNG", "*.png")])
        if ruta:
            self.imagen_qr.save(ruta)


if __name__ == "__main__":
    GeneradorQR().mainloop()
