import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# ===============================
# 1. Definir variables difusas
# ===============================
temp = ctrl.Antecedent(np.arange(16, 39, 1), 'temperatura')
hum = ctrl.Antecedent(np.arange(20, 91, 1), 'humedad')
vent = ctrl.Consequent(np.arange(0, 101, 1), 'ventilador')
frio = ctrl.Consequent(np.arange(0, 101, 1), 'frio')

# Funciones de membresía
temp['baja']     = fuzz.trapmf(temp.universe, [16, 16, 20, 22])
temp['confort']  = fuzz.trimf(temp.universe, [20, 24, 26])
temp['alta']     = fuzz.trimf(temp.universe, [24, 30, 32])
temp['muy_alta'] = fuzz.trapmf(temp.universe, [30, 34, 38, 38])

hum['baja']  = fuzz.trapmf(hum.universe, [20, 20, 30, 40])
hum['media'] = fuzz.trimf(hum.universe, [35, 50, 65])
hum['alta']  = fuzz.trapmf(hum.universe, [60, 75, 90, 90])

for var in (vent, frio):
    var['baja']   = fuzz.trapmf(var.universe, [0, 0, 20, 35])
    var['media']  = fuzz.trimf(var.universe, [25, 45, 55])
    var['alta']   = fuzz.trimf(var.universe, [50, 70, 80])
    var['maxima'] = fuzz.trapmf(var.universe, [75, 90, 100, 100])

# ===============================
# 2. Reglas difusas
# ===============================
rule1 = ctrl.Rule(temp['baja'] & hum['baja'], (vent['baja'], frio['baja']))
rule2 = ctrl.Rule(temp['baja'] & hum['alta'], (vent['media'], frio['baja']))
rule3 = ctrl.Rule(temp['confort'] & hum['alta'], (vent['alta'], frio['media']))
rule4 = ctrl.Rule(temp['alta'] & hum['media'], (vent['maxima'], frio['alta']))
rule5 = ctrl.Rule(temp['muy_alta'], (vent['maxima'], frio['maxima']))

ac_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5])
ac = ctrl.ControlSystemSimulation(ac_ctrl)

# ===============================
# 3. Interfaz Tkinter
# ===============================
def calcular():
    try:
        t = float(entry_temp.get())
        h = float(entry_hum.get())

        # Verificar rangos
        if not (16 <= t <= 38 and 20 <= h <= 90):
            messagebox.showwarning("Valores fuera de rango", 
                                   "Temperatura debe estar entre 16-38 °C\nHumedad entre 20-90 %")
            return

        ac.input['temperatura'] = t
        ac.input['humedad'] = h
        ac.compute()

        res_vent = ac.output['ventilador']
        res_frio = ac.output['frio']

        label_result.config(
            text=f"Temp={t}°C, Hum={h}%\n"
                 f"Ventilador: {res_vent:.1f}%\n"
                 f"Frío: {res_frio:.1f}%"
        )
        
        evaluar()

    except ValueError:
        messagebox.showerror("Error", "Ingrese valores numéricos válidos.")

def evaluar():
    try:
        t = float(entry_temp.get())
        h = float(entry_hum.get())

        # Reglas manuales (texto)
        if t <= 22 and h <= 40:
            resultado = "Ventilador: BAJA\nFrío: BAJO"
        elif t <= 22 and h >= 60:
            resultado = "Ventilador: MEDIA\nFrío: BAJO"
        elif 23 <= t <= 26 and h >= 60:
            resultado = "Ventilador: ALTA\nFrío: MEDIO"
        elif 27 <= t <= 30 and 40 <= h <= 65:
            resultado = "Ventilador: MÁXIMA\nFrío: ALTO"
        elif t >= 31:
            resultado = "Ventilador: MÁXIMA\nFrío: MÁXIMO"
        else:
            resultado = "Condición no definida en las reglas básicas."

        # Ventana emergente con el resultado
        messagebox.showinfo("Resultado", 
                            f"Temperatura: {t} °C\nHumedad: {h} %\n\n{resultado}")

    except ValueError:
        messagebox.showerror("Error", "Por favor ingrese valores numéricos válidos.")



# Ventana principal
root = tk.Tk()
root.title("Control Difuso de Aire Acondicionado")
root.geometry("350x300")
root.resizable(False, False)

# Widgets
frame = ttk.Frame(root, padding=20)
frame.pack(fill="both", expand=True)

ttk.Label(frame, text="Temperatura (°C):").grid(row=0, column=0, sticky="w")
entry_temp = ttk.Entry(frame)
entry_temp.grid(row=0, column=1, pady=5)

ttk.Label(frame, text="Humedad (%):").grid(row=1, column=0, sticky="w")
entry_hum = ttk.Entry(frame)
entry_hum.grid(row=1, column=1, pady=5)

btn = ttk.Button(frame, text="Calcular", command=calcular)
btn.grid(row=2, column=0, columnspan=2, pady=15)

label_result = ttk.Label(frame, text="Ingrese valores y presione Calcular",
                         font=("Arial", 11), justify="center")
label_result.grid(row=3, column=0, columnspan=2, pady=20)

root.mainloop()