"""Main PySide6 interface for creating, joining, and playing Esm-Famil rooms."""

import socket
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QSpinBox, QCheckBox, QMessageBox, QStackedWidget,
    QListWidget, QFormLayout, QGroupBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QInputDialog
)
from core.game import make_room_code, random_letter, DEFAULT_CATEGORIES, valid_answer
from networking.host import HostServer
from networking.client import GameClient

class Bridge(QObject):
    """Carry networking callbacks safely into the Qt GUI event system."""
    message = Signal(dict)
    status = Signal()

class MainWindow(QMainWindow):
    """Provide the graphical interface and coordinate game and network events."""

    def __init__(self):
        """Initialize the main window, application state, signals, and interface."""
        super().__init__()
        self.setWindowTitle("اسم‌فامیل | بازی چندنفره")
        self.resize(900, 650)
        self.bridge = Bridge()
        self.bridge.message.connect(self.handle_network_message)
        self.bridge.status.connect(self.refresh_players)
        self.server = None
        self.client = None
        self.is_host = False
        self.host_plays = True
        self.room_code = ""
        self.player_name = ""
        self.players = {}
        self.answers = {}
        self.scores = {}
        self.categories = DEFAULT_CATEGORIES[:]
        self.letter = ""
        self.round_active = False
        self._build()

    def _build(self):
        """Create the pages, controls, layouts, tables, and button connections."""
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        title = QLabel("🎮 اسم‌فامیل آنلاین")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:28px;font-weight:bold;padding:18px")
        layout.addWidget(title)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack)
        self.home = QWidget()
        h = QVBoxLayout(self.home)
        h.addWidget(QLabel("به بازی اسم‌فامیل خوش آمدید"))
        b1 = QPushButton("ساخت اتاق")
        b2 = QPushButton("ورود به اتاق")
        b1.clicked.connect(self.show_create)
        b2.clicked.connect(self.show_join)
        h.addWidget(b1); h.addWidget(b2)
        h.addStretch()
        self.stack.addWidget(self.home)

        self.create_page = QWidget()
        c = QVBoxLayout(self.create_page)
        form = QFormLayout()
        self.host_name = QLineEdit()
        self.host_name.setPlaceholderText("نام میزبان")
        self.host_play = QCheckBox("من هم به‌عنوان میزبان بازی می‌کنم")
        self.host_play.setChecked(True)
        self.host_play.setToolTip("اگر تیک را بردارید، میزبان فقط بازی را مدیریت می‌کند و می‌تواند پاسخ‌ها و امتیازها را ببیند و امتیازها را تغییر دهد.")
        self.max_players = QSpinBox(); self.max_players.setRange(2, 6); self.max_players.setValue(6)
        self.port = QSpinBox(); self.port.setRange(1024, 65535); self.port.setValue(45821)
        form.addRow("نام شما:", self.host_name)
        form.addRow("ظرفیت کل اتاق:", self.max_players)
        form.addRow("پورت اتصال:", self.port)
        form.addRow("نقش میزبان:", self.host_play)
        c.addLayout(form)
        create = QPushButton("ایجاد اتاق")
        create.clicked.connect(self.create_room)
        back = QPushButton("بازگشت")
        back.clicked.connect(lambda: self.stack.setCurrentWidget(self.home))
        c.addWidget(create); c.addWidget(back); c.addStretch()
        self.stack.addWidget(self.create_page)

        self.join_page = QWidget()
        j = QVBoxLayout(self.join_page)
        jf = QFormLayout()
        self.join_name = QLineEdit()
        self.join_host = QLineEdit("192.168.1.10")
        self.join_port = QSpinBox(); self.join_port.setRange(1024,65535); self.join_port.setValue(45821)
        self.join_code = QLineEdit(); self.join_code.setMaxLength(6)
        jf.addRow("نام شما:", self.join_name)
        jf.addRow("آدرس میزبان:", self.join_host)
        jf.addRow("پورت:", self.join_port)
        jf.addRow("کد دعوت:", self.join_code)
        j.addLayout(jf)
        join = QPushButton("ورود")
        join.clicked.connect(self.join_room)
        back2 = QPushButton("بازگشت"); back2.clicked.connect(lambda: self.stack.setCurrentWidget(self.home))
        j.addWidget(join); j.addWidget(back2); j.addStretch()
        self.stack.addWidget(self.join_page)

        self.lobby = QWidget()
        l = QVBoxLayout(self.lobby)
        self.room_info = QLabel()
        self.room_info.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.room_info.setStyleSheet("font-size:17px;padding:12px;background:#e8f1ff;color:#152238")
        l.addWidget(self.room_info)
        self.player_list = QListWidget(); l.addWidget(self.player_list)
        self.start_button = QPushButton("شروع بازی")
        self.start_button.clicked.connect(self.start_game)
        l.addWidget(self.start_button)
        self.leave_button = QPushButton("خروج از اتاق")
        self.leave_button.clicked.connect(self.leave_room)
        l.addWidget(self.leave_button)
        self.stack.addWidget(self.lobby)

        self.game_page = QWidget()
        g = QVBoxLayout(self.game_page)
        self.game_status = QLabel("بازی آماده است")
        self.game_status.setStyleSheet("font-size:22px;font-weight:bold")
        g.addWidget(self.game_status)
        self.answer_table = QTableWidget(0, 3)
        self.answer_table.setHorizontalHeaderLabels(["بازیکن", "دسته‌بندی", "پاسخ"])
        self.answer_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        g.addWidget(self.answer_table)
        self.answer_inputs = QWidget()
        ai = QFormLayout(self.answer_inputs)
        self.inputs = {}
        for cat in self.categories:
            edit = QLineEdit()
            edit.setPlaceholderText(f"پاسخ برای {cat}")
            self.inputs[cat] = edit
            ai.addRow(cat + ":", edit)
        g.addWidget(self.answer_inputs)
        row = QHBoxLayout()
        self.finish_button = QPushButton("پایان پاسخ‌دهی من")
        self.finish_button.clicked.connect(self.finish_answers)
        self.next_button = QPushButton("دور بعدی (میزبان)")
        self.next_button.clicked.connect(self.next_round)
        row.addWidget(self.finish_button); row.addWidget(self.next_button)
        g.addLayout(row)
        self.score_table = QTableWidget(0, 3)
        self.score_table.setHorizontalHeaderLabels(["بازیکن", "امتیاز", "عملیات میزبان"])
        self.score_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        g.addWidget(self.score_table)
        self.back_home = QPushButton("خروج از بازی")
        self.back_home.clicked.connect(self.leave_room)
        g.addWidget(self.back_home)
        self.stack.addWidget(self.game_page)
        self._style()

    def _style(self):
        """Apply the shared visual styles to the application widgets."""
        self.setStyleSheet("""
            QWidget { font-size:14px; }
            QPushButton { padding:10px; min-height:22px; }
            QLineEdit, QSpinBox { padding:8px; }
            QGroupBox { font-weight:bold; }
            QTableWidget { min-height:150px; }
        """)

    def show_create(self):
        """Display the page used to configure and create a room."""
        self.stack.setCurrentWidget(self.create_page)

    def show_join(self):
        """Display the page used to enter an existing room."""
        self.stack.setCurrentWidget(self.join_page)

    def local_ip(self):
        """Find the local network IP address used by other devices to reach the host."""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("192.0.2.1", 80))
            return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"
        finally:
            s.close()

    def create_room(self):
        """Validate host settings, start the room server, and display invitation details."""
        name = self.host_name.text().strip()
        if not name:
            QMessageBox.warning(self, "خطا", "نام میزبان را وارد کنید.")
            return
        self.is_host = True
        self.host_plays = self.host_play.isChecked()
        self.player_name = name
        self.room_code = make_room_code()
        if self.host_plays:
            self.players["HOST"] = {"name": name, "host": True}
            self.scores["HOST"] = 0
        self.max_room_players = self.max_players.value()
        try:
            self.server = HostServer(self.room_code, lambda m: self.bridge.message.emit(m),
                                     lambda: self.bridge.status.emit(), self.port.value())
            self.server.start()
        except OSError as exc:
            QMessageBox.critical(self, "خطای شبکه", f"امکان باز کردن پورت وجود ندارد:\n{exc}")
            return
        ip = self.local_ip()
        self.room_info.setText(
            f"کد دعوت: {self.room_code}\nآدرس میزبان: {ip}\nپورت: {self.port.value()}\n"
            "مهمان‌ها باید هر سه مورد را وارد کنند. برای اینترنت، تنظیم Port Forwarding لازم است."
        )
        self.start_button.setVisible(True)
        self.refresh_players()
        self.stack.setCurrentWidget(self.lobby)

    def join_room(self):
        """Validate guest details and connect to the selected host room."""
        name, host, code = self.join_name.text().strip(), self.join_host.text().strip(), self.join_code.text().strip().upper()
        if not name or not host or len(code) != 6:
            QMessageBox.warning(self, "اطلاعات ناقص", "نام، آدرس میزبان و کد ۶ حرفی را وارد کنید.")
            return
        self.is_host = False
        self.player_name = name
        try:
            self.client = GameClient(host, self.join_port.value(), code, name,
                                     lambda m: self.bridge.message.emit(m),
                                     lambda e: self.bridge.message.emit({"type":"disconnect","message":e}))
            self.client.connect()
            self.room_code = code
            self.room_info.setText("در حال اتصال به اتاق...")
            self.start_button.setVisible(False)
            self.stack.setCurrentWidget(self.lobby)
        except Exception as exc:
            QMessageBox.critical(self, "اتصال ناموفق", f"اتصال برقرار نشد:\n{exc}")

    def handle_network_message(self, msg):
        """Update the GUI and game state in response to a received network message."""
        typ = msg.get("type")
        if typ == "error":
            QMessageBox.warning(self, "خطا", msg.get("message", "خطای اتصال"))
        elif typ == "joined":
            self.room_info.setText(f"با موفقیت وارد اتاق شدید.\nکد اتاق: {self.room_code}")
        elif typ == "player_joined":
            self.players[msg["player_id"]] = {"name": msg["name"], "host": False}
            self.scores.setdefault(msg["player_id"], 0)
            self.refresh_players()
        elif typ == "player_left":
            self.players.pop(msg.get("player_id"), None)
            self.refresh_players()
        elif typ == "round_start":
            self.letter = msg["letter"]
            self.categories = msg["categories"]
            self.answers = {}
            self.game_status.setText(f"حرف این دور: {self.letter}")
            self.answer_inputs.setVisible(True)
            self.finish_button.setVisible(not self.is_host or self.host_plays)
            for cat in self.categories:
                if cat not in self.inputs:
                    edit = QLineEdit()
                    self.inputs[cat] = edit
                    self.answer_inputs.layout().addRow(cat + ":", edit)
                self.inputs[cat].clear()
                self.inputs[cat].setVisible(True)
            for cat, edit in self.inputs.items():
                edit.setVisible(cat in self.categories)
            self.round_active = True
            self.stack.setCurrentWidget(self.game_page)
            self.refresh_scores()
        elif typ == "answer":
            pid = msg["player_id"]
            self.answers[pid] = msg["answers"]
            self.refresh_answers()
        elif typ == "finished":
            self.game_status.setText(f"{msg.get('name','بازیکن')} پاسخ‌دهی را تمام کرد!")
        elif typ == "scores":
            self.scores.update(msg.get("scores", {}))
            self.refresh_scores()
        elif typ == "disconnect":
            QMessageBox.warning(self, "ارتباط", msg.get("message", "ارتباط قطع شد."))

    def refresh_players(self):
        """Refresh the lobby player list using the latest connected-player data."""
        if self.is_host and self.server:
            remote = self.server.get_players()
            for p in remote:
                self.players[p["id"]] = {"name": p["name"], "host": False}
                self.scores.setdefault(p["id"], 0)
        self.player_list.clear()
        for pid, p in self.players.items():
            role = "میزبان" if p.get("host") else "بازیکن"
            self.player_list.addItem(f'{p["name"]} — {role}')
        if self.is_host and hasattr(self, "max_room_players"):
            self.start_button.setEnabled(len(self.players) < self.max_room_players or len(self.players) == self.max_room_players)

    def start_game(self):
        """Check that the host can start the game and begin the first round."""
        if not self.is_host:
            return
        count = len(self.players) + (0 if self.host_plays else 1)
        if count < 2:
            QMessageBox.warning(self, "بازیکن کافی نیست", "برای شروع حداقل دو بازیکن لازم است.")
            return
        self.next_round()

    def next_round(self):
        """Choose a new round letter, reset round answers, and notify all players."""
        if not self.is_host:
            return
        self.letter = random_letter()
        self.answers = {}
        self.round_active = True
        msg = {"type":"round_start", "letter":self.letter, "categories":self.categories}
        self.handle_network_message(msg)
        if self.server:
            self.server.broadcast(msg)
        self.refresh_answers()

    def finish_answers(self):
        """Collect the current player answers and notify the room that submission is complete."""
        data = {}
        for cat in self.categories:
            value = self.inputs[cat].text().strip()
            if value and not valid_answer(value, self.letter):
                QMessageBox.warning(self, "پاسخ نامعتبر", f"پاسخ «{value}» باید با حرف «{self.letter}» شروع شود.")
                return
            data[cat] = value
        if self.is_host:
            self.answers["HOST"] = data
            self.refresh_answers()
        elif self.client:
            self.client.send({"type":"answer", "answers":data})
        if self.is_host and self.server:
            self.server.broadcast({"type":"finished", "name":self.player_name})
        elif self.client:
            self.client.send({"type":"finished"})
        self.finish_button.setEnabled(False)

    def refresh_answers(self):
        """Rebuild the answer table from the answers received for the current round."""
        self.answer_table.setRowCount(0)
        for pid, ans in self.answers.items():
            name = self.players.get(pid, {}).get("name", self.player_name if pid == "HOST" else pid)
            for cat, value in ans.items():
                r = self.answer_table.rowCount()
                self.answer_table.insertRow(r)
                self.answer_table.setItem(r,0,QTableWidgetItem(name))
                self.answer_table.setItem(r,1,QTableWidgetItem(cat))
                self.answer_table.setItem(r,2,QTableWidgetItem(value))

    def refresh_scores(self):
        """Rebuild the score table and show score-edit controls to the host."""
        self.score_table.setRowCount(0)
        for pid, p in self.players.items():
            r = self.score_table.rowCount()
            self.score_table.insertRow(r)
            self.score_table.setItem(r,0,QTableWidgetItem(p["name"]))
            self.score_table.setItem(r,1,QTableWidgetItem(str(self.scores.get(pid,0))))
            if self.is_host:
                btn = QPushButton("تغییر امتیاز")
                btn.clicked.connect(lambda checked=False, player_id=pid: self.change_score(player_id))
                self.score_table.setCellWidget(r,2,btn)
            else:
                self.score_table.setItem(r,2,QTableWidgetItem("—"))

    def change_score(self, pid):
        """Ask the host for a replacement score and broadcast the updated scores."""
        current = self.scores.get(pid,0)
        value, ok = QInputDialog.getInt(self, "تغییر امتیاز", "امتیاز جدید:", current, -9999, 99999)
        if ok:
            self.scores[pid] = value
            self.refresh_scores()
            if self.server:
                self.server.broadcast({"type":"scores","scores":self.scores})

    def leave_room(self):
        """Close active network connections, clear room data, and return to the home page."""
        if self.client:
            self.client.close()
            self.client = None
        if self.server:
            self.server.stop()
            self.server = None
        self.is_host = False
        self.players.clear(); self.scores.clear(); self.answers.clear()
        self.stack.setCurrentWidget(self.home)

    def closeEvent(self, event):
        """Clean up room connections before the main window closes."""
        self.leave_room()
        event.accept()
