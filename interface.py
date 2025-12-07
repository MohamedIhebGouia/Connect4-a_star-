# Interface Tkinter (modifiée pour annuler la recherche A* en cours via stop_event)
import threading
import queue
import random
import tkinter as tk
from tkinter import messagebox
from connect4 import Connect4
from a_star import a_star_search

CELL = 80
C_RADIUS = 32
AI_MAX_EXP = 3000

class Connect4GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect-4 (6x7) - Vous: X  |  IA: O")
        self.game = Connect4(cols=7, rows=6, k=4)
        self.current = 'X'
        self.ai_queue = queue.Queue()
        self.ai_thread = None
        self.ai_stop_event = None   # threading.Event used to cancel IA
        self.input_enabled = True

        w = self.game.cols * CELL
        h = self.game.rows * CELL

        self.canvas = tk.Canvas(root, width=w, height=h, bg='blue')
        self.canvas.pack(side=tk.TOP)
        self.canvas.bind("<Button-1>", self.on_click)

        ctrl = tk.Frame(root)
        ctrl.pack(side=tk.TOP, fill=tk.X)
        self.status = tk.Label(ctrl, text="À vous (X). Cliquez une colonne.", anchor='w')
        self.status.pack(side=tk.LEFT, padx=6)
        tk.Button(ctrl, text="Nouvelle partie", command=self.restart).pack(side=tk.RIGHT, padx=6)

        self.draw_board()
        self.root.after(100, self.check_ai_result)

    def draw_board(self):
        self.canvas.delete("all")
        for c in range(self.game.cols):
            for r in range(self.game.rows):
                x0 = c * CELL + (CELL - 2*C_RADIUS)//2
                y0 = (self.game.rows - 1 - r) * CELL + (CELL - 2*C_RADIUS)//2
                x1 = x0 + 2*C_RADIUS
                y1 = y0 + 2*C_RADIUS
                val = self.game.cell(c, r)
                if val == 'X':
                    color = 'red'
                elif val == 'O':
                    color = 'yellow'
                else:
                    color = 'white'
                self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline='black')

    def on_click(self, event):
        if not self.input_enabled:
            return
        col = event.x // CELL
        if col < 0 or col >= self.game.cols:
            return
        if col not in self.game.legal_moves():
            messagebox.showinfo("Colonne pleine", "Choisissez une autre colonne.")
            return
        if self.current != 'X':
            return
        self.game.drop(col, 'X')
        self.draw_board()
        if self.game.check_victory_from_last(col):
            self.status.config(text="Vous (X) avez gagné !")
            messagebox.showinfo("Fin", "Félicitations — vous avez gagné !")
            self.input_enabled = False
            return
        if self.game.is_full():
            self.status.config(text="Match nul.")
            messagebox.showinfo("Fin", "Match nul (plateau plein).")
            self.input_enabled = False
            return
        self.current = 'O'
        self.start_ai_move()

    def start_ai_move(self):
        # annuler toute recherche IA précédente si elle existe
        if self.ai_stop_event is not None:
            self.ai_stop_event.set()
        # nouveau stop_event pour cette recherche
        self.ai_stop_event = threading.Event()
        self.input_enabled = False
        self.status.config(text="IA réfléchit...")
        board_copy = self.game.clone()

        def run_ai(board_snapshot, stop_evt):
            # effectue la recherche A* ; a_star_search vérifie stop_evt
            try:
                path, _ = a_star_search(board_snapshot, start_player='O', goal_player='O', max_expansions=AI_MAX_EXP, stop_event=stop_evt)
                self.ai_queue.put(('done', path))
            except Exception as e:
                self.ai_queue.put(('error', str(e)))

        self.ai_thread = threading.Thread(target=run_ai, args=(board_copy, self.ai_stop_event), daemon=True)
        self.ai_thread.start()

    def check_ai_result(self):
        try:
            msg, payload = self.ai_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self.check_ai_result)
            return

        if msg == 'error':
            messagebox.showerror("Erreur IA", f"Erreur pendant recherche IA: {payload}")
            self.status.config(text="Erreur IA — voir console.")
            self.input_enabled = True
            self.current = 'X'
            return

        path = payload
        chosen_col = None
        if path:
            first = path[0]
            if isinstance(first, tuple) and len(first) == 2:
                col, pl = first
                if pl == 'O' and col in self.game.legal_moves():
                    chosen_col = col
        if chosen_col is None:
            legal = self.game.legal_moves()
            if legal:
                chosen_col = random.choice(legal)
        if chosen_col is not None:
            self.game.drop(chosen_col, 'O')
            self.draw_board()
            if self.game.check_victory_from_last(chosen_col):
                self.status.config(text="IA (O) a gagné.")
                messagebox.showinfo("Fin", "L'IA (O) a gagné.")
                self.input_enabled = False
                self.current = None
                return
            if self.game.is_full():
                self.status.config(text="Match nul.")
                messagebox.showinfo("Fin", "Match nul (plateau plein).")
                self.input_enabled = False
                self.current = None
                return
        self.current = 'X'
        self.input_enabled = True
        self.status.config(text="À vous (X). Cliquez une colonne.")
        self.root.after(100, self.check_ai_result)

    def restart(self):
        # si IA réfléchit, on demande d'annuler la recherche en cours
        if self.ai_thread and self.ai_thread.is_alive():
            # lever le stop_event pour interrompre la recherche A*
            if self.ai_stop_event is not None:
                self.ai_stop_event.set()
        self.game = Connect4(cols=7, rows=6, k=4)
        self.current = 'X'
        self.input_enabled = True
        self.draw_board()
        self.status.config(text="Nouvelle partie — À vous (X).")

if __name__ == '__main__':
    root = tk.Tk()
    app = Connect4GUI(root)
    root.mainloop()