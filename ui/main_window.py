
import tkinter as tk
from queue import Empty, Queue
from threading import Thread
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from src.search_controller import SearchController
from ui.object_labels import OBJECT_LABELS


class MainWindow:

    def __init__(self, root, detector):

        self.root = root
        self.controller = SearchController(detector)
        self.classes = detector.get_classes()
        self.search_results = Queue()

        self.root.title("Video Finder")
        self.root.geometry("650x560")
        self.root.minsize(460, 500)

        self.video_path = None

        self.create_widgets()

    def create_widgets(self):

        # Container principal
        main_frame = ttk.Frame(self.root, padding=25)
        main_frame.pack(fill="both", expand=True)

        # Título
        title = ttk.Label(
            main_frame,
            text="Video Finder",
            font=("Arial", 22, "bold")
        )
        title.pack(pady=(0, 5))

        subtitle = ttk.Label(
            main_frame,
            text="Encontre objetos em gravações de vídeo"
        )
        subtitle.pack(pady=(0, 30))

        # Seleção de vídeo
        video_label = ttk.Label(
            main_frame,
            text="Arquivo de vídeo:",
            font=("Arial", 11, "bold")
        )
        video_label.pack(anchor="w")

        video_frame = ttk.Frame(main_frame)
        video_frame.pack(fill="x", pady=10)

        self.video_entry = ttk.Entry(
            video_frame,
            state="readonly"
        )
        self.video_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=5
        )

        self.select_button = ttk.Button(
            video_frame,
            text="Selecionar",
            command=self.select_video
        )
        self.select_button.pack(side="right", padx=(10, 0))

        # Seleção de objeto
        object_label = ttk.Label(
            main_frame,
            text="Objeto procurado:",
            font=("Arial", 11, "bold")
        )
        object_label.pack(anchor="w", pady=(20, 5))

        self.object_combo = ttk.Combobox(
            main_frame,
            values=[OBJECT_LABELS.get(name, name) for name in self.classes],
            state="readonly"
        )

        self.object_combo.pack(fill="x", ipady=5)

        if self.classes:
            self.object_combo.current(self.classes.index("car") if "car" in self.classes else 0)

        # Botão de pesquisa
        self.search_button = ttk.Button(
            main_frame,
            text="Iniciar pesquisa",
            command=self.start_search
        )
        self.search_button.pack(fill="x", pady=(35, 15), ipady=8)

        # Status
        self.status_label = ttk.Label(
            main_frame,
            text="Aguardando seleção do vídeo...",
            foreground="gray"
        )
        self.status_label.pack()

        self.results_text = ScrolledText(main_frame, height=7, state="disabled")
        self.results_text.pack(fill="both", expand=True, pady=(12, 0))

    def select_video(self):

        path = filedialog.askopenfilename(
            title="Selecione um vídeo",
            filetypes=[
                ("Arquivos de vídeo", "*.mp4 *.avi *.mov *.mkv"),
                ("Todos os arquivos", "*.*")
            ]
        )

        if path:

            self.video_path = path

            self.video_entry.config(state="normal")
            self.video_entry.delete(0, tk.END)
            self.video_entry.insert(0, path)
            self.video_entry.config(state="readonly")
            self.show_results("")

            self.status_label.config(
                text="Vídeo selecionado!",
                foreground="green"
            )

    def start_search(self):

        if not self.video_path:
            messagebox.showwarning(
                "Atenção",
                "Selecione um vídeo primeiro."
            )
            return

        selected_index = self.object_combo.current()
        if selected_index < 0:
            messagebox.showwarning(
                "Atenção",
                "Selecione um objeto para pesquisar."
            )
            return

        target = self.classes[selected_index]
        self.search_button.config(state="disabled")
        self.select_button.config(state="disabled")
        self.object_combo.config(state="disabled")
        self.show_results("")
        self.status_label.config(
            text=f"Pesquisando por {self.object_combo.get()}...",
            foreground="gray"
        )
        worker = Thread(
            target=self.run_search,
            args=(self.video_path, target),
            daemon=True
        )
        try:
            worker.start()
        except RuntimeError as error:
            self.search_results.put((None, str(error)))
        self.root.after(100, self.check_search_results)

    def run_search(self, video_path, target):
        try:
            intervals = self.controller.search_video(video_path, target)
        except Exception as error:
            self.search_results.put((None, str(error) or type(error).__name__))
        else:
            self.search_results.put((intervals, None))

    def check_search_results(self):
        try:
            intervals, error = self.search_results.get_nowait()
        except Empty:
            self.root.after(100, self.check_search_results)
            return

        self.search_button.config(state="normal")
        self.select_button.config(state="normal")
        self.object_combo.config(state="readonly")
        if error is not None:
            self.status_label.config(text="Falha na pesquisa.", foreground="red")
            messagebox.showerror("Erro na pesquisa", error, parent=self.root)
            return

        if not intervals:
            self.status_label.config(text="Nenhum objeto encontrado.", foreground="gray")
            return

        count = len(intervals)
        summary = "1 intervalo encontrado." if count == 1 else f"{count} intervalos encontrados."
        self.status_label.config(text=summary, foreground="green")
        format_timestamp = self.controller.clip_extractor.format_timestamp
        self.show_results("\n".join(
            f"{format_timestamp(start)} – {format_timestamp(end)}"
            for start, end in intervals
        ))

    def show_results(self, content):
        self.results_text.config(state="normal")
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert("1.0", content)
        self.results_text.config(state="disabled")


