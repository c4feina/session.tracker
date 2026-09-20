import json
import os
import time
import tkinter as tk
from datetime import datetime
from tkinter import ttk


DATA_FILE = "sessions.json"

BG_COLOR = "#181818"
SECONDARY_BG = "#242424"
TEXT_COLOR = "#E00000"
ACCENT_COLOR = "#8A3F3F"


# CARGAMOS LAS SESIONES SI YA EXISTEN
def load_sessions():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    # SI EL JSON ESTA VACIO O ROTO ARRANCAMOS DE CERO
    except json.JSONDecodeError:
        return []


# GUARDAMOS TODAS LAS SESIONES EN EL JSON
def save_sessions(sessions):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(
            sessions,
            file,
            indent=4,
            ensure_ascii=False
        )


# CARGAMOS TODO AL ARRANCAR EL PROGRAMA
sessions = load_sessions()


# VENTANA PRINCIPAL
root = tk.Tk()

root.title("PC Session Tracker")
root.geometry("500x400")
root.configure(bg=BG_COLOR)


# VARIABLES DEL CRONOMETRO
start_time = None
session_started_at = None
current_activity = None
timer_running = False


# ESTILO DEL COMBOBOX
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Dark.TCombobox",
    fieldbackground=SECONDARY_BG,
    background=SECONDARY_BG,
    foreground=TEXT_COLOR,
    arrowcolor=TEXT_COLOR,
    bordercolor=SECONDARY_BG
)


def update_timer():
    global start_time
    global timer_running

    if timer_running:
        # CALCULAMOS CUANTO TIEMPO PASO
        elapsed_time = int(
            time.monotonic() - start_time
        )

        # PASAMOS LOS SEGUNDOS A HORAS, MINUTOS Y SEGUNDOS
        hours = elapsed_time // 3600
        minutes = (elapsed_time % 3600) // 60
        seconds = elapsed_time % 60

        # ACTUALIZAMOS EL CRONOMETRO
        timer_label.config(
            text=f"{hours:02}:{minutes:02}:{seconds:02}"
        )

        # REPETIMOS ESTO CADA 1 SEGUNDO
        root.after(1000, update_timer)


def start_session():
    global start_time
    global session_started_at
    global current_activity
    global timer_running

    # SI YA ESTA CORRIENDO NO HACEMOS NADA
    if timer_running:
        return

    # GUARDAMOS LA ACTIVIDAD QUE ELEGIMOS
    current_activity = activity_selector.get()

    # ESTO LO USAMOS PARA MEDIR EL TIEMPO
    start_time = time.monotonic()

    # ESTO GUARDA LA HORA REAL EN LA QUE ARRANCAMOS
    session_started_at = datetime.now()

    timer_running = True

    # BLOQUEAMOS EL SELECTOR MIENTRAS CORRE LA SESION
    activity_selector.config(state="disabled")

    update_timer()


def stop_session():
    global start_time
    global session_started_at
    global current_activity
    global timer_running
    global sessions

    # SI NO HAY SESION ACTIVA NO HACEMOS NADA
    if not timer_running:
        return

    timer_running = False

    # CALCULAMOS CUANTO DURO LA SESION
    duration_seconds = int(
        time.monotonic() - start_time
    )

    session_ended_at = datetime.now()

    # ARMAMOS LOS DATOS DE LA SESION
    session = {
        "activity": current_activity,
        "started_at": session_started_at.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "ended_at": session_ended_at.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "duration_seconds": duration_seconds
    }

    # METEMOS LA SESION EN LA LISTA
    sessions.append(session)

    # GUARDAMOS TODO EN EL JSON
    save_sessions(sessions)

    # VOLVEMOS A HABILITAR EL SELECTOR
    activity_selector.config(state="readonly")

    print(
        f"Sesión guardada: "
        f"{current_activity} - "
        f"{duration_seconds} segundos"
    )


# TITULO
title_label = tk.Label(
    root,
    text="PC SESSION TRACKER",
    font=("Segoe UI", 20, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
)

title_label.pack(pady=20)


# TEXTO DE ACTIVIDAD
activity_label = tk.Label(
    root,
    text="Actividad:",
    font=("Segoe UI", 11),
    bg=BG_COLOR,
    fg=TEXT_COLOR
)

activity_label.pack()


# ACTIVIDADES DISPONIBLES
activities = [
    "Programar",
    "Estudiar",
    "Hacking",
    "Trabajar",
    "Descanso",
    "Viciar"
]


# SELECTOR DE ACTIVIDAD
activity_selector = ttk.Combobox(
    root,
    values=activities,
    state="readonly",
    style="Dark.TCombobox",
    font=("Segoe UI", 11)
)

activity_selector.set("Programar")
activity_selector.pack(pady=10)


# CRONOMETRO
timer_label = tk.Label(
    root,
    text="00:00:00",
    font=("Segoe UI", 36, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
)

timer_label.pack(pady=20)


# BOTON PARA ARRANCAR
start_button = tk.Button(
    root,
    text="A MANDARLE",
    command=start_session,
    font=("Segoe UI", 11, "bold"),
    bg=ACCENT_COLOR,
    fg="white",
    activebackground="#6E3232",
    activeforeground="white",
    relief="flat",
    cursor="hand2"
)

start_button.pack(
    pady=10,
    ipadx=20,
    ipady=5
)


# BOTON PARA FRENAR
stop_button = tk.Button(
    root,
    text="BASTA CHE",
    command=stop_session,
    font=("Segoe UI", 11),
    bg=SECONDARY_BG,
    fg=TEXT_COLOR,
    activebackground="#333333",
    activeforeground="white",
    relief="flat",
    cursor="hand2"
)

stop_button.pack(
    ipadx=20,
    ipady=5
)


root.mainloop()

