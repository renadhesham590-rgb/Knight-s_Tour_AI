"""Game-style Tkinter interface for the Knight's Tour project.

The algorithms run in a worker thread. Their returned paths are animated on the
board in the main Tkinter thread, keeping the interface responsive.
"""
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from backtracking_algorithm import run_backtracking
from genetic_algorithm import genetic_algorithm
from memetic_algorithm import memetic_algorithm
from utils import is_valid_tour
from comparison import compare_results, show_comparison
from visualization import BoardView

BG = "#F3F7F7"
PANEL = "#FFFFFF"
PANEL_2 = "#EAF2F1"
GOLD = "#178C85"
TEXT = "#263B40"
MUTED = "#71858A"
BLUE = "#279BB8"
GREEN = "#269B78"


class KnightTourApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Knight's Tour | Puzzle Solver")
        self.root.geometry("1280x820")
        self.root.minsize(1050, 720)
        self.root.configure(bg=BG)
        self.results = {}
        self.animation_after = None
        self.animation_delay = 50
        self.worker_running = False

        # Algorithm control settings
        self.population_var = tk.StringVar(value="50")
        self.generations_var = tk.StringVar(value="180")
        # Used to request algorithm cancellation
        self.stop_event = threading.Event()

        self.current_result = None
        self._configure_styles()
        self._build()
        self._draw_empty_board()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Dark.TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=GOLD, bordercolor="#C8D9D7")
        style.map("Dark.TCombobox", fieldbackground=[("readonly", PANEL_2)],
                  foreground=[("readonly", TEXT)])

    def _button(self, parent, text, command, primary=False, width=None):
        bg = "#178C85" if primary else "#E5EFEE"
        active = "#11766F" if primary else "#D3E4E1"
        button = tk.Button(parent, text=text, command=command, bg=bg, fg="#FFFFFF" if primary else TEXT,
                           activebackground=active, activeforeground="#FFFFFF" if primary else TEXT,
                           relief="flat", bd=0, font=("Segoe UI", 10, "bold"),
                           padx=17, pady=10, cursor="hand2", width=width)
        return button

    def _build(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 12))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        tk.Label(brand, text="♞", bg=BG, fg=GOLD,
                 font=("Segoe UI Symbol", 34, "bold")).pack(side="left", padx=(0, 12))
        title_box = tk.Frame(brand, bg=BG)
        title_box.pack(side="left")
        tk.Label(title_box, text="KNIGHT'S TOUR", bg=BG, fg=GOLD,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(title_box, text="PUZZLE SOLVER  •  BACKTRACKING  •  GENETIC  •  MEMETIC",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(1, 0))
        self.header_status = tk.Label(header, text="READY TO PLAY", bg="#DDF1E9", fg=GREEN,
                                      font=("Segoe UI", 9, "bold"), padx=14, pady=8)
        self.header_status.pack(side="right", pady=8)

        # Settings strip.
        settings = tk.Frame(self.root, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        settings.pack(fill="x", padx=24, pady=(0, 16))
        tk.Label(settings, text="BOARD SIZE", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, padx=(16, 7), pady=(11, 4), sticky="w")
        self.size_var = tk.IntVar(value=5)
        size_box = ttk.Spinbox(settings, from_=1, to=12, textvariable=self.size_var, width=5,
                               font=("Segoe UI", 10), state="readonly")
        size_box.grid(row=1, column=0, padx=(16, 18), pady=(0, 12), sticky="w")
        tk.Label(settings, text="START ROW", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=1, padx=7, pady=(11, 4), sticky="w")
        self.start_row_var = tk.IntVar(value=0)
        ttk.Spinbox(settings, from_=0, to=11, textvariable=self.start_row_var, width=4, state="readonly").grid(row=1, column=1, padx=7, pady=(0,12), sticky="w")
        tk.Label(settings, text="START COLUMN", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=2, padx=7, pady=(11, 4), sticky="w")
        self.start_col_var = tk.IntVar(value=0)
        ttk.Spinbox(settings, from_=0, to=11, textvariable=self.start_col_var, width=4, state="readonly").grid(row=1, column=2, padx=7, pady=(0,12), sticky="w")
        # SOLVING ALGORITHM
        tk.Label(settings, text="SOLVING ALGORITHM", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).grid(
             row=0, column=3, padx=7, pady=(11, 4), sticky="w")
        self.algorithm_var = tk.StringVar(value="Backtracking")
        self.algorithm_box = ttk.Combobox(settings, textvariable=self.algorithm_var, state="readonly", 
                                          values=[
                                               "Backtracking",
                                               "Genetic Algorithm",
                                               "Memetic Algorithm",
                                               "Compare all"],
                                               width=19,
                                               style="Dark.TCombobox",
                                               font=("Segoe UI", 10)
        )
        self.algorithm_box.grid(row=1, column=3, padx=7, pady=(0, 12), sticky="w")
        # GENERATIONS
        tk.Label(settings, text="GENERATIONS", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).grid(
             row=0, column=4, padx=7, pady=(11, 4), sticky="w")
        ttk.Entry(settings, textvariable=self.generations_var, width=7
                  ).grid(row=1, column=4, padx=7, pady=(0, 12), sticky="w")
        # POPULATION SIZE
        tk.Label(settings, text="POPULATION SIZE", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")
                 ).grid(row=0, column=5, padx=7, pady=(11, 4), sticky="w")
        ttk.Entry(settings, textvariable=self.population_var, width=7
                  ).grid(row=1, column=5, padx=7, pady=(0, 12), sticky="w")
        # SOLVE BUTTON
        self.solve_button = self._button(settings, "▶  SOLVE TOUR", self.solve, primary=True)
        self.solve_button.grid(row=1, column=6, padx=8, pady=(0, 12))
        # RESET BUTTON
        self._button(settings, "↻  RESET", self.clear
                     ).grid(row=1, column=7, padx=8, pady=(0, 12))
        # COMPARE BUTTON
        self._button(settings, "▥  COMPARE", self.show_saved_comparison
                     ).grid(row=1, column=8, padx=8, pady=(0, 12))
        # STOP BUTTON
        self.stop_button = self._button(settings, "■  STOP", self.stop_algorithm)
        self.stop_button.grid(row=1, column=9, padx=8, pady=(0, 12))
        self.stop_button.configure(state="disabled")

        settings.grid_columnconfigure(10, weight=1)


        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        board_panel = tk.Frame(body, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        board_panel.pack(side="left", fill="both", expand=True, padx=(0, 14))
        board_head = tk.Frame(board_panel, bg=PANEL)
        board_head.pack(fill="x", padx=18, pady=(14, 4))
        tk.Label(board_head, text="THE GAME BOARD", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        self.progress_label = tk.Label(board_head, text="0% COMPLETE", bg=PANEL, fg=BLUE,
                                        font=("Segoe UI", 9, "bold"))
        self.progress_label.pack(side="right")
        self.speed_button = self._button(
            board_head,
            "⏩ FAST FORWARD",
            self.speed_up_animation)
        self.speed_button.pack(side="right", padx=12)
        self.skip_button = self._button(board_head, "⏭ SKIP TO RESULT", self.skip_to_result)
        self.skip_button.pack(side="right", padx=12)
        self.board_view = BoardView(board_panel, bg=PANEL)
        self.board_view.pack(fill="both", expand=True, padx=12, pady=(2, 14))

        side = tk.Frame(body, bg=BG, width=300)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)
        self._build_stat_card(side)
        self._build_result_card(side)
        self._build_info_card(side)

        footer = tk.Frame(self.root, bg="#E6EFEE", height=34)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        self.status_var = tk.StringVar(value="Choose your board and algorithm, then solve the tour.")
        tk.Label(footer, textvariable=self.status_var, bg="#E6EFEE", fg=MUTED,
                 font=("Segoe UI", 9), anchor="w").pack(fill="both", padx=25)

    def _build_stat_card(self, parent):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(fill="x", pady=(0, 12))
        tk.Label(card, text="LIVE GAME STATS", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(13, 9))
        row = tk.Frame(card, bg=PANEL)
        row.pack(fill="x", padx=14, pady=(0, 13))
        self.time_value = self._stat(row, "EXECUTION TIME", "—")
        self.moves_value = self._stat(row, "SQUARES VISITED", "0 / 25")

    def _stat(self, parent, label, value):
        box = tk.Frame(parent, bg=PANEL_2, padx=10, pady=9)
        box.pack(side="left", fill="both", expand=True, padx=3)
        tk.Label(box, text=label, bg=PANEL_2, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        value_label = tk.Label(box, text=value, bg=PANEL_2, fg=TEXT,
                                font=("Segoe UI", 12, "bold"))
        value_label.pack(anchor="w", pady=(4, 0))
        return value_label

    def _build_result_card(self, parent):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(fill="both", expand=True, pady=(0, 12))
        tk.Label(card, text="TOUR RESULTS", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(13, 8))
        self.result_status = tk.Label(card, text="Waiting for a solution", bg=PANEL, fg=MUTED,
                                      font=("Segoe UI", 10, "bold"), wraplength=245, justify="left")
        self.result_status.pack(anchor="w", padx=15, pady=(0, 8))
        self.details = tk.Text(card, height=12, bg="#F4F8F7", fg=TEXT, insertbackground=TEXT,
                               relief="flat", bd=0, wrap="word", font=("Consolas", 9),
                               padx=11, pady=10, state="disabled")
        self.details.pack(fill="both", expand=True, padx=12, pady=(0, 13))

    def _build_info_card(self, parent):
        card = tk.Frame(parent, bg=PANEL, highlightbackground="#D5E2E0", highlightthickness=1)
        card.pack(fill="x")
        tk.Label(card, text="HOW TO PLAY", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=15, pady=(12, 5))
        tk.Label(card, text="The knight must visit every square exactly once. Choose an algorithm and watch its tour unfold.",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9), wraplength=255,
                 justify="left").pack(anchor="w", padx=15, pady=(0, 13))

    def _draw_empty_board(self):
        self.root.update_idletasks()
        self.board_view.draw(int(self.size_var.get()), [])

    def solve(self):
        if self.worker_running:
            return
        try:
            n = int(self.size_var.get())
            if not 1 <= n <= 12:
                raise ValueError("Choose a board size between 1 and 12.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Invalid board size", str(exc))
            return

        #Warning for board sizes with no complete tour
        if 2 <= n <= 4:
            messagebox.showwarning(
                "No Complete Tour Possible",
                "A complete Knight's Tour is impossible on a board of this size."
                "The algorithm will attempt to find the longest partial tour."
            )

        try:
            start_row = int(self.start_row_var.get())
            start_col = int(self.start_col_var.get())
            if not (0 <= start_row < n and 0 <= start_col < n):
                raise ValueError("Starting row and column must be within the board size.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Invalid starting position", str(exc))
            return

        start = (start_row, start_col)

        # Read GA and MA parameters
        choice = self.algorithm_var.get()
        try:
            population_text = self.population_var.get().strip()
            generations_text = self.generations_var.get().strip()
            population_size = int(population_text) if population_text else 50
            generations = int(generations_text) if generations_text else 180
            if not 10 <= population_size <= 200:
                raise ValueError("Population size must be between 10 and 200.")
            if not 10 <= generations <= 1000:
                raise ValueError("Generations must be between 10 and 1000.")

        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Invalid Parameters", str(exc))
            return

        #Check whether a complete tour is possible
        if n % 2 == 1 and (start_row + start_col) % 2 != 0:
            messagebox.showwarning(
                "Impossible starting position",
                "A complete Knight's Tour is impossible from this starting position on an odd-sized board."
                "The algorithm will still run, but will return a partial tour."
            )

        names = ["Backtracking", "Genetic Algorithm", "Memetic Algorithm"] if choice == "Compare all" else [choice]
        if "Backtracking" in names and n > 6:
            if not messagebox.askyesno("Backtracking warning", "Backtracking can take a long time on larger boards. Continue?"):
                if len(names) == 1:
                    return
                names.remove("Backtracking")
        if not names:
            return

        self.stop_event.clear()
        self.worker_running = True
        self.stop_button.configure(state="normal")
        self.solve_button.configure(state="disabled", text="RUNNING…")
        self.header_status.configure(text="SOLVING", fg=GOLD, bg="#FFF0D8")
        self.status_var.set("Algorithm is running. The interface will remain responsive.")
        self.result_status.configure(text="Searching for a complete tour…", fg=BLUE)
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", "Please wait while the algorithm searches…")
        self.details.configure(state="disabled")
        self.progress_label.configure(text="SEARCHING…")
        self.board_view.draw(n, [])

        def worker():
            outputs = []
            error = None
            try:
                for name in names:
                    if name == "Backtracking":
                        result = run_backtracking(
                            n,
                            start_row=start_row,
                            start_col=start_col,
                            cancelled=self.stop_event.is_set
                        )
                    elif name == "Genetic Algorithm":
                        result = genetic_algorithm(
                            n,
                            start=start,
                            population_size=population_size,
                            generations=generations,
                            cancelled=self.stop_event.is_set
                        )
                    else:
                        result = memetic_algorithm(
                            n,
                            start=start,
                            population_size=population_size,
                            generations=generations,
                            cancelled=self.stop_event.is_set
                        )
                    result["board_size"] = n
                    outputs.append(result)
            except Exception as exc:  # deliver worker errors safely to Tk
                error = str(exc)
            self.root.after(0, lambda: self._finish_worker(n, choice, outputs, error))

        threading.Thread(target=worker, daemon=True).start()

    def stop_algorithm(self):
        if self.worker_running:
            self.stop_event.set()
            self.stop_button.configure(state="disabled")
            self.status_var.set("Stopping algorithm...")
            self.header_status.configure(
                text="STOPPING",
                fg=GOLD,
                bg="#FFF0D8"
        )

    def speed_up_animation(self):
        if self.animation_after is None:
            return
        if self.animation_delay == 50:
            self.animation_delay = 10
            self.speed_button.configure(text="⏩ FAST FORWARD: x2")
        elif self.animation_delay == 10:
            self.animation_delay = 1
            self.speed_button.configure(text="⏩ FAST FORWARD: MAX")
        else:
            self.animation_delay = 50
            self.speed_button.configure(text="⏩ FAST FORWARD")

    def skip_to_result(self):
        if self.animation_after is None:
            return
        self.root.after_cancel(self.animation_after)
        self.animation_after = None
        self.animation_delay = 50
        self.speed_button.configure(text="⏩ FAST FORWARD")
        if self.current_result is None:
            return
        best = self.current_result
        n = best["board_size"]
        # Display the final board immediately.
        self.board_view.draw(
            n,
            best["path"],
            visible_steps=len(best["path"]))
        # Display the final statistics.
        outputs = [
            self.results[(n, result["algorithm"])]
            for result in self._last_outputs]
        self._show_final_results(
            n,
            outputs,
            self._last_choice,
            best["path"])

    def _finish_worker(self, n, choice, outputs, error):
        self.worker_running = False
        self.solve_button.configure(state="normal", text="▶  SOLVE TOUR")
        if error:
            self.header_status.configure(text="ERROR", fg="#C75B51", bg="#FCE6E3")
            self.status_var.set("The solver returned an error.")
            messagebox.showerror("Solver error", error)
            return
        if not outputs:
            self.status_var.set("No algorithm was run.")
            return
        for result in outputs:
            self.results[(n, result["algorithm"])] = result
        best = max(outputs, key=lambda r: (r["success"], len(r["path"])))
        self.current_result = best
        self._last_outputs = outputs
        self._last_choice = choice
        if best["algorithm"] == "Backtracking" and best.get("events"):
            self._animate_backtracking_events(n, best, outputs, choice)
        else:
            self._animate_result(n, best["path"], outputs, choice)
            self._animate_result(n, best["path"], outputs, choice)

    def _animate_result(self, n, path, outputs, choice):
        """Reveal the route while gliding the knight smoothly between square centres."""
        import time

        if self.animation_after:
            self.root.after_cancel(self.animation_after)
            self.animation_after = None

        total = len(path)
        self.board_view.draw(n, path, visible_steps=1 if total else 0,
                             knight_position=path[0] if total else None)
        self.time_value.configure(text=f'{max(r["execution_time"] for r in outputs):.4f}s')
        self.moves_value.configure(text=f'{1 if total else 0} / {n*n}')
        self.progress_label.configure(text=f"{int((1 if total else 0)/(n*n)*100)}% COMPLETE")

        if total <= 1:
            self._show_final_results(n, outputs, choice, path)
            return

        # Each knight move takes about 190 ms and is redrawn at ~60 frames/second.
        # Smoothstep easing removes the abrupt start/stop feeling of square-by-square jumps.
        move_duration = 190
        frame_interval = 16
        segment = 1
        segment_started = time.perf_counter()

        def animate_frame():
            nonlocal segment, segment_started
            if segment >= total:
                self.board_view.draw(n, path, visible_steps=total)
                self.moves_value.configure(text=f"{total} / {n*n}")
                self.progress_label.configure(text=f"{int(total/(n*n)*100)}% COMPLETE")
                self._show_final_results(n, outputs, choice, path)
                return

            elapsed_ms = (time.perf_counter() - segment_started) * 1000
            raw = min(1.0, elapsed_ms / move_duration)
            eased = raw * raw * (3.0 - 2.0 * raw)

            r0, c0 = path[segment - 1]
            r1, c1 = path[segment]
            row = r0 + (r1 - r0) * eased
            col = c0 + (c1 - c0) * eased

            # Keep the already completed route visible while the knight glides.
            self.board_view.move_knight(row, col)
            progress = segment - 1 + eased
            self.moves_value.configure(text=f"{min(total, int(progress + 1))} / {n*n}")
            self.progress_label.configure(
                text=f"{int(min(total, progress + 1)/(n*n)*100)}% COMPLETE"
            )

            if raw >= 1.0:
                segment += 1
                segment_started = time.perf_counter()
                self.board_view.draw(n, path, visible_steps=segment,
                                     knight_position=path[segment - 1])
                self.moves_value.configure(text=f"{segment} / {n*n}")
                self.progress_label.configure(text=f"{int(segment/(n*n)*100)}% COMPLETE")

            self.animation_after = self.root.after(frame_interval, animate_frame)

        animate_frame()

    def _animate_backtracking_events(self, n, best, outputs, choice):
        """Animate every visit and unvisit made by Backtracking."""

        if self.animation_after:
            self.root.after_cancel(self.animation_after)
            self.animation_after = None

        self.animation_delay = 50
        self.speed_button.configure(text="⏩ FAST FORWARD")
        events = best["events"]
        active_path = []
        event_index = 0
        total_events = len(events)

        self.time_value.configure(
            text=f'{best["execution_time"]:.4f}s'
        )
        self.moves_value.configure(text=f"0 / {n*n}")
        self.progress_label.configure(text="0% COMPLETE")
        self.header_status.configure(
            text="EXPLORING",
            fg=GOLD,
            bg="#FFF0D8"
        )
        self.status_var.set("Backtracking is exploring possible moves...")

        self.board_view.draw(n, [])

        def animate_next_event():
            nonlocal event_index

            if event_index >= total_events:
                self.animation_after = None
                self.animation_delay = 50
                self.speed_button.configure(text="⏩ FAST FORWARD")

                # Show the final successful path, or an empty board
                # if no complete tour was found.
                self.board_view.draw(
                    n,
                    best["path"],
                    visible_steps=len(best["path"])
                )

                self._show_final_results(
                    n, outputs, choice, best["path"]
                )
                return

            event = events[event_index]
            position = event["position"]

            if event["type"] == "visit":
                active_path.append(position)

            elif event["type"] == "backtrack":
                if active_path and active_path[-1] == position:
                    active_path.pop()

            # Redraw the board after every visit or backtrack.
            self.board_view.draw(
                n,
                active_path,
                visible_steps=len(active_path),
                knight_position=(
                    active_path[-1] if active_path else None
                )
            )

            # Update the live statistics.
            visited = len(active_path)

            self.moves_value.configure(
                text=f"{visited} / {n*n}"
            )

            self.progress_label.configure(
                text=f"{int(visited/(n*n)*100)}% COMPLETE"
            )

            event_name = (
                "Visiting" if event["type"] == "visit"
                else "Backtracking from"
            )

            row, col = position

            self.status_var.set(
                f"{event_name} square ({row}, {col}) | "
                f"Event {event_index + 1} / {total_events}"
            )

            event_index += 1

            self.animation_after = self.root.after(
                self.animation_delay,
                animate_next_event
            )

        animate_next_event()

    def _show_final_results(self, n, outputs, choice, path):
        self.animation_after = None
        best = max(outputs, key=lambda r: (r["success"], len(r["path"])))
        valid = is_valid_tour(path, n)
        success = bool(best["success"] and valid)
        #Update live stats with final result
        visited = len(path)
        self.moves_value.configure(text=f"{visited} / {n*n}")
        self.progress_label.configure(text=f"{int(visited/(n*n)*100)}% COMPLETE")
        self.header_status.configure(text="TOUR COMPLETED" if success else "PARTIAL TOUR",
                                     fg=GREEN if success else "#F0A35B",
                                     bg="#DDF1E9" if success else "#FFF0D8")
        self.result_status.configure(text="Congratulations! Complete tour found." if success else "Best partial path found.",
                                     fg=GREEN if success else "#F0A35B")
        lines = []
        for result in outputs:
            lines.extend([
                result["algorithm"].upper(),
                f'Status: {"SUCCESS" if result["success"] else "PARTIAL"}',
                f'Squares: {len(result["path"])} / {n*n}',
                f'Time: {result["execution_time"]:.6f} sec',
                f'Iterations: {result.get("iterations", result.get("recursive_calls", 0))}',
                f'Valid tour: {is_valid_tour(result["path"], n)}',
                "─" * 27
            ])
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", "\n".join(lines))
        self.details.configure(state="disabled")
        self.status_var.set("Tour animation finished. Use Compare to review saved algorithm runs.")
        if choice == "Compare all":
            show_comparison(self.root, compare_results(outputs))

    def show_saved_comparison(self):
        rows = compare_results(list(self.results.values()))
        if not rows:
            messagebox.showinfo("No saved runs", "Solve at least one board before comparing algorithms.")
            return
        show_comparison(self.root, rows)

    def clear(self):
        if self.worker_running:
            messagebox.showinfo("Solver is running", "Wait for the current run to finish before resetting the board.")
            return
        if self.animation_after:
            self.root.after_cancel(self.animation_after)
            self.animation_after = None
        n = int(self.size_var.get())
        self.board_view.draw(n, [])
        self.time_value.configure(text="—")
        self.moves_value.configure(text=f"0 / {n*n}")
        self.progress_label.configure(text="0% COMPLETE")
        self.result_status.configure(text="Waiting for a solution", fg=MUTED)
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.configure(state="disabled")
        self.header_status.configure(text="READY TO PLAY", fg=GREEN, bg="#DDF1E9")
        self.status_var.set("Board reset. Choose an algorithm and solve again.")
        self.animation_delay = 50
        self.speed_button.configure(text="⏩ FAST FORWARD")


def launch():
    root = tk.Tk()
    KnightTourApp(root)
    root.mainloop()