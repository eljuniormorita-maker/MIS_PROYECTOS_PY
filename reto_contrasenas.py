import random
import string
import subprocess
import platform
import tkinter as tk
from tkinter import messagebox

class ErrorBaseCazador(Exception):
    pass

class ErrorTamanoMinimo(ErrorBaseCazador):
    def __init__(self, mensaje="El tamaño de la clave debe ser de al menos 8 caracteres."):
        super().__init__(mensaje)

class ErrorFormatoNumero(ErrorBaseCazador):
    def __init__(self, mensaje="Entrada invalida: por favor escribe solo numeros enteros."):
        super().__init__(mensaje)

class ErrorClaveDebil(ErrorBaseCazador):
    def __init__(self, mensaje="La clave generada no supero los filtros de seguridad."):
        super().__init__(mensaje)

class Contrasena:
    SIMBOLOS_PERMITIDOS = "¿¡?=)(/¨*+-%&$#!."

    def __init__(self, tamano: int):
        self.tamano = tamano
        self.clave_generada =""

    def crear_clave(self) -> str:
        bolsa_caracteres = (
            string.ascii_uppercase +
            string.ascii_lowercase +
            string.digits +
            self.SIMBOLOS_PERMITIDOS
        )

        if self.tamano > len(bolsa_caracteres):
            raise ErrorTamanoMinimo(f"El tamaño maximo sin repetir es {len(bolsa_caracteres)}.")

        if random.random() < 0.20:
            bolsa_debil = string.ascii_lowercase + string.digits
            caracteres_elegidos = random.sample(bolsa_debil, self.tamano)
            random.shuffle(caracteres_elegidos)
        else:
            caracteres_elegidos = [
                random.choice(string.ascii_uppercase),
                random.choice(string.ascii_lowercase),
                random.choice(string.digits),
                random.choice(self.SIMBOLOS_PERMITIDOS)
            ]
            disponibles = list(set(bolsa_caracteres) - set(caracteres_elegidos))
            caracteres_elegidos.extend(random.sample(disponibles, self.tamano - 4))
            random.shuffle(caracteres_elegidos)

        self.clave_generada = "".join(caracteres_elegidos)
        return self.clave_generada

    def verificar_reglas(self) -> bool:
        if len(self.clave_generada) < 8:
            raise ErrorClaveDebil("Tiene menos de 8 caracteres. ")
        if len(set(self.clave_generada)) != len(self.clave_generada):
            raise ErrorClaveDebil("Contiene caracteres duplicados. ")
        if not any(letra.isupper() for letra in self.clave_generada):
            raise ErrorClaveDebil("No incluye ninguna letra mayuscula.")
        if not any(letra.islower() for letra in self.clave_generada):
            raise ErrorClaveDebil("No incluye ninguna letra minuscula.")
        if not any(digito.isdigit() for digito in self.clave_generada):
            raise ErrorClaveDebil("No incluye ningun numero.")
        if not any(simbolo in self.SIMBOLOS_PERMITIDOS for simbolo in self.clave_generada):
            raise ErrorClaveDebil("No incluye ningun simbolo especial de la lista.")
        return True

    def __str__(self):
        return f"Contraseña: {self.clave_generada} | Tamaño: {self.tamano}"

class Cofre:
    def __init__(self, categoria: str, valor_puntos: int, color_ui: str):
        self.categoria = categoria
        self.valor_puntos = valor_puntos
        self.color_ui = color_ui

    def revelar_recompensa(self) -> str:
        return f"Abriste un Cofre {self.categoria}."

class CofreComun(Cofre):
    def __init__(self):
        super().__init__("Comun", 10, "#4CAF50")

    def revelar_recompensa(self) -> str:
        return f"[Cofre {self.categoria}] Recompensa basica obtenida: +{self.valor_puntos} puntos."

class CofreRaro(Cofre):
    def __init__(self):
        super().__init__("Raro", 25, "#29B6F6")

    def revelar_recompensa(self) -> str:
        return f"[Cofre {self.categoria}] ¡Gran hallazgo! Sumas +{self.valor_puntos} puntos."

class CofreLegendario(Cofre):
    def __init__(self):
        super().__init__("Legendario", 50, "#FFD54F")

    def revelar_recompensa(self) -> str:
        return f"[Cofre {self.categoria}] ¡TESORO EPICO! Ganas +{self.valor_puntos} puntos."

class CofreMaldito(Cofre):
    def __init__(self):
        super().__init__("Maldito", -20, "#EF5350")

    def revelar_recompensa(self) -> str:
        return f"[Cofre {self.categoria}] ¡MALDICION! Clave insegura ({self.valor_puntos} puntos)."

class JuegoCazador:
    def __init__(self, ventana_principal: tk.Tk):
        self.ventana = ventana_principal
        self.ventana.title("Reto Contraseñas - Cazador de Cofres")
        self.ventana.geometry("500x440")
        self.ventana.resizable(True, True)
        self.ventana.configure(bg="#1E1E2E")

        self.puntos_totales = 0
        self.intentos = 0

        self.clave_actual = ""
        self.clave_visible = False
        self._armar_pantalla()

    def _armar_pantalla(self):

        banner = tk.Label(
            self.ventana, text="Reto Contraseñas: Cazador de Cofres",
            font=("Segoe UI", 14, "bold"), bg="#11111B", fg="#CDD6F4", pady=14
        )
        banner.pack(fill=tk.X)

        panel_marcador =tk.Frame(self.ventana, bg="#1E1E2E", pady=12)
        panel_marcador.pack()

        self.texto_puntos = tk.Label(
            panel_marcador, text="Puntos: 0",
            font=("Segoe UI", 13, "bold"), bg="#1E1E2E", fg="#A6E3A1"
        )
        self.texto_puntos.grid(row=0, column=0, padx=25)
        
        self.texto_intentos = tk.Label(
            panel_marcador, text="Rondas: 0",
            font=("Segoe UI", 13), bg="#1E1E2E", fg="#BAC2DE"
        )
        self.texto_intentos.grid(row=0, column=1, padx=25)

        panel_entrada = tk.Frame(self.ventana, bg="#1E1E2E", pady=8)
        panel_entrada.pack()

        tk.Label(
            panel_entrada, text="Longitud deseada (min. 8):",
            font=("Segoe UI", 11), bg="#1E1E2E", fg="#CDD6F4"
        ).grid(row=0, column=0, padx=8)

        self.caja_tamano = tk.Entry(
            panel_entrada, font=("Segoe UI", 12, "bold"), width=7,
            justify="center", bg="#313244", fg="white", insertbackground="white", relief="flat"
        )
        
        self.caja_tamano.grid(row=0, column=1, padx=8)

        boton_ejecutar = tk.Button(
            self.ventana, text="Generar Clave y Abrir Cofre",
            font=("Segoe UI", 11, "bold"), bg="#89B4FA", fg="#11111B",
            activebackground="#74C7EC", padx=18, pady=8, relief="flat",
            cursor="hand2", command=self.ejecutar_ronda
        )
        boton_ejecutar.pack(pady=12)

        tk.Label(
            self.ventana, text="Contraseña generada:",
            font=("Segoe UI", 10), bg="#1E1E2E", fg="#A6ADC8"
        ).pack()

        self.visor_clave = tk.Label(
            self.ventana, text="", font=("Consolas", 15, "bold"),
            bg="#11111B", fg="#F9E2AF", width=34, pady=8, wraplength=460
        )
        self.visor_clave.pack(pady=6)

        self.boton_ver = tk.Button(
            self.ventana, text="Ver",
            font=("Segoe UI", 10, "bold"), bg="#F9E2AF", fg="#11111B",
            padx=12, pady=4, relief="flat", cursor="hand2", command=self.alternar_visibilidad
        )
        self.boton_ver.pack(pady=2)

        self.boton_copiar = tk.Button(
            self.ventana, text="Copiar",
            font=("Segoe UI", 10, "bold"), bg="#A6E3A1", fg="#11111B",
            padx=12, pady=4, relief="flat", cursor="hand2", command=self.copiar_clave
        )
        self.boton_copiar.pack(pady=2)

        self.visor_resultado = tk.Label(
            self.ventana, text="Define la longitud y presiona el boton para iniciar el reto.",
            font=("Segoe UI", 11, "bold"), bg="#1E1E2E", fg="#BAC2DE",
            wraplength=440, pady=10
        )
        self.visor_resultado.pack()

        boton_terminar = tk.Button(
            self.ventana, text="Terminar Partida",
            font=("Segoe UI", 10, "bold"), bg="#F38BA8", fg="#11111B",
            padx=14, pady=5, relief="flat", cursor="hand2", command=self.cerrar_partida
        )
        boton_terminar.pack(pady=8)

    def copiar_clave(self):
        if not self.clave_actual:
            messagebox.showwarning("Sin clave", "Primero genera una clave para copiarla.")
            return

        try:
            self.ventana.clipboard_clear()
            self.ventana.clipboard_append(self.clave_actual)
            self.ventana.update()
        except Exception:
            pass

        try:
            sistema = platform.system()
            if sistema == "Windows":
                subprocess.run("clip", input=self.clave_actual.encode("utf-8"), check=True)

            elif sistema == "Darwin":
                proceso = subprocess.Popen("pbcopy", stdin=subprocess.PIPE)
                proceso.communicate(self.clave_actual.encode("utf-8"))

            else:
                try:
                    proceso = subprocess.Popen(["xclip", "-selection", "clipboard"], stdin=subprocess.PIPE)
                    proceso.communicate(self.clave_actual.encode("utf-8"))

                except FileNotFoundError:
                    proceso = subprocess.Popen(["xsel", "--clipboard", "--input"], stdin=subprocess.PIPE)
                    proceso.communicate(self.clave_actual.encode("utf-8"))
        except Exception:
            pass
        messagebox.showinfo("Copiado", "Clave copiada al portapapeles.")
        
    
    def alternar_visibilidad(self):
        if not self.clave_actual:
            messagebox.showwarning("Sin clave", "Primero genera una clave para poder verla.")
            return
        if self.clave_visible:
            self.visor_clave.config(text="********")
            self.boton_ver.config(text="Ver")
            self.clave_visible = False
        else:
            self.visor_clave.config(text=self.clave_actual)
            self.boton_ver.config(text="Ocultar")
            self.clave_visible = True

    def leer_tamano_usuario(self) -> int:
        dato = self.caja_tamano.get().strip()

        try:
            numero = int(dato)
        except ValueError:
            raise ErrorFormatoNumero()
        if numero < 8:
            raise ErrorTamanoMinimo()
        return numero

    def sortear_cofre_premio(self) -> Cofre:
        cofres_posibles = [CofreComun(), CofreRaro(), CofreLegendario()]
        return random.choices(cofres_posibles, weights=[60, 30, 10], k=1)[0]

    def ejecutar_ronda(self):
        try:
            tamano = self.leer_tamano_usuario()
            self.intentos += 1

            objeto_clave = Contrasena(tamano)
            nueva_clave = objeto_clave.crear_clave()
            self.clave_actual = nueva_clave
            self.clave_visible = False
            self.visor_clave.config(text="********")
            self.boton_ver.config(text="Ver")

            objeto_clave.verificar_reglas()

            cofre_ganado = self.sortear_cofre_premio()
            self.puntos_totales += cofre_ganado.valor_puntos
            self.visor_resultado.config(
                text=cofre_ganado.revelar_recompensa(),
                fg=cofre_ganado.color_ui
            )
        except (ErrorFormatoNumero, ErrorTamanoMinimo) as error_entrada:
            messagebox.showwarning("Dato Incorrecto", str(error_entrada))

        except ErrorClaveDebil as error_seguridad:
            cofre_castigo = CofreMaldito()
            self.puntos_totales += cofre_castigo.valor_puntos
            self.visor_resultado.config(
                text=f"{cofre_castigo.revelar_recompensa()}\nDetalle: {error_seguridad}",
                fg=cofre_castigo.color_ui
            )
        
        finally:
            self.texto_puntos.config(text=f"Puntos: {self.puntos_totales}")
            self.texto_intentos.config(text=f"Rondas: {self.intentos}")

    def cerrar_partida(self):
        messagebox.showinfo(
            "Resumen Final",
            f"Reto finalizado.\n\nTotal de rondas: {self.intentos}\nPuntaje acumulado: {self.puntos_totales} pts"
        )
        self.ventana.destroy()

if __name__ == "__main__":
    raiz = tk.Tk()
    aplicacion = JuegoCazador(raiz)
    raiz.mainloop()
