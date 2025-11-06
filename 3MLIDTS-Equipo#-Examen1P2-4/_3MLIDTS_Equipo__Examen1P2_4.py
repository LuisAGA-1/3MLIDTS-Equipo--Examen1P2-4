import tkinter as tk
from tkinter import messagebox
import re
import serial
import threading
import time


SERIAL_PORT = "COM7"  
BAUDRATE = 9600

name_re = re.compile(r'^[A-Za-z ]+$')
date_re = re.compile(r'^(0[1-9]|[12]\d|3[01])/(0[1-9]|1[0-2])/\d{4}$')

root = tk.Tk()
root.title("ExaPractico4 - Python")

tk.Label(root, text="Nombre:").grid(row=0, column=0, sticky="e")
ent_name = tk.Entry(root); ent_name.grid(row=0, column=1)
lbl_name_err = tk.Label(root, text="", fg="red"); lbl_name_err.grid(row=0, column=2)

tk.Label(root, text="Fecha (dd/mm/yyyy):").grid(row=1, column=0, sticky="e")
ent_date = tk.Entry(root); ent_date.grid(row=1, column=1)
lbl_date_err = tk.Label(root, text="", fg="red"); lbl_date_err.grid(row=1, column=2)

tk.Label(root, text="RAW:").grid(row=2, column=0, sticky="e")
lbl_raw = tk.Label(root, text="---"); lbl_raw.grid(row=2, column=1)

tk.Label(root, text="Celsius:").grid(row=3, column=0, sticky="e")
lbl_c = tk.Label(root, text="---"); lbl_c.grid(row=3, column=1)

tk.Label(root, text="Fahrenheit:").grid(row=4, column=0, sticky="e")
lbl_f = tk.Label(root, text="---"); lbl_f.grid(row=4, column=1)

lbl_serial = tk.Label(root, text="Serial: Desconocido")
lbl_serial.grid(row=5, column=0, columnspan=2)

servo_state = {"on": False}

def toggle_servo():
    if ser is None or not ser.is_open:
        messagebox.showerror("Error", "Puerto serial no conectado")
        return
    servo_state["on"] = not servo_state["on"]
    cmd = "S1\n" if servo_state["on"] else "S0\n"
    ser.write(cmd.encode())
    btn_servo.config(text="Apagar servo" if servo_state["on"] else "Encender servo")
    lbl_servo.config(text="ON" if servo_state["on"] else "OFF")

btn_servo = tk.Button(root, text="Encender servo", command=toggle_servo)
btn_servo.grid(row=6, column=0)
lbl_servo = tk.Label(root, text="OFF")
lbl_servo.grid(row=6, column=1)

def on_name_key(event=None):
    text = ent_name.get()
    if text and not name_re.match(text):
        lbl_name_err.config(text="Nombre invalido")
    else:
        lbl_name_err.config(text="")

def on_name_leave(event=None):
    text = ent_name.get().strip()
    if not text:
        lbl_name_err.config(text="Nombre requerido")
    elif not name_re.match(text):
        lbl_name_err.config(text="Solo letras y espacios")
    else:
        lbl_name_err.config(text="")

def on_date_key(event=None):
    text = ent_date.get()
    if text and not date_re.match(text):
        lbl_date_err.config(text="Formato dd/mm/yyyy")
    else:
        lbl_date_err.config(text="")

def on_date_leave(event=None):
    text = ent_date.get().strip()
    if not text:
        lbl_date_err.config(text="Fecha requerida")
    elif not date_re.match(text):
        lbl_date_err.config(text="Formato invalido")
    else:
        lbl_date_err.config(text="")

ent_name.bind("<KeyRelease>", on_name_key)
ent_name.bind("<FocusOut>", on_name_leave)
ent_date.bind("<KeyRelease>", on_date_key)
ent_date.bind("<FocusOut>", on_date_leave)

ser = None

def serial_thread():
    global ser
    try:
        ser = serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1)
        lbl_serial.config(text=f"Serial: {SERIAL_PORT} @ {BAUDRATE}")
        while True:
            line = ser.readline().decode(errors='ignore').strip()
            if line:
                if line.startswith("RAW:"):
                    raw = line[4:]
                    try:
                        r = int(raw)
                        c = r * 0.4887585532746823
                        f = c * 9.0 / 5.0 + 32.0
                        lbl_raw.config(text=str(r))
                        lbl_c.config(text=f"{c:.2f} C")
                        lbl_f.config(text=f"{f:.2f} F")
                    except:
                        pass
                elif line.startswith("TEMP:"):
                    try:
                        c = float(line[5:])
                        f = c * 9.0 / 5.0 + 32.0
                        lbl_c.config(text=f"{c:.2f} C")
                        lbl_f.config(text=f"{f:.2f} F")
                    except:
                        pass
            time.sleep(0.05)
    except Exception as e:
        lbl_serial.config(text="Serial: error -> " + str(e))

threading.Thread(target=serial_thread, daemon=True).start()

root.mainloop()

