import sys
import ctypes
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, QVBoxLayout,
                            QHBoxLayout, QLabel, QToolBar, QAction, QLineEdit, QFrame, QCheckBox,
                            QTableWidget, QGridLayout, QMessageBox, QTableWidgetItem)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt, QSize, QTimer
import time
# Імпорт власних функцій для взаємодії з DLL
from dllBridge import makeAttempt, generateNewSecret, getSecret

# Головне вікно гри
class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUi()
    
    # Ініціалізація всіх елементів графічного інтерфейсу
    def initUi(self):
        # Параметри вікна програми
        self.setFixedSize(450, 900)                                     
        self.setWindowTitle("Bulls and Cows")                         
        self.setWindowIcon(QIcon("icons\\logo.png"))    
        
        # Список чекбоксів для допоміжної логіки користувача
        self.checkboxes = []

        # Таймер для відліку часу гри
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.updateTimer)
        self.startTime = None

        # Статус-бар
        self.createStatusBar()

        # Центральний віджет і основні Layout-и
        centralWidget = QWidget()
        self.setCentralWidget(centralWidget)
        
        mainVLayout = QVBoxLayout(centralWidget)
        horizontalLayout = QHBoxLayout()

        # Побудова основних секцій інтерфейсу
        self.createMenuAndToolBar()
        mainVLayout.addLayout(self.createInputSection())
        horizontalLayout.addWidget(self.createTableSection())
        mainVLayout.addLayout(horizontalLayout)
        mainVLayout.addWidget(self.createBottomGrid())
    
    # Запуск таймера гри
    def startTimer(self):
        self.startTime = time.time()
        self.timer.start(100)
    
    def updateTimer(self):
        elapsed = int(time.time() - self.startTime)
        minutes = elapsed // 60
        seconds = elapsed % 60
        self.leftLabel.setText(f"Time: {minutes:02d}:{seconds:02d}")

    # Оновлення відображення часу, що минув з початку гри
    def createStatusBar(self):
        self.leftLabel = QLabel("Time: 00:00")
        self.leftLabel.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)        
        self.statusBar().addPermanentWidget(self.leftLabel)

    # Створення меню та панелі інструментів 
    def createMenuAndToolBar(self):
        
        # Панель інструментів
        self.toolbar = QToolBar("Main Toolbar")
        self.toolbar.setIconSize(QSize(32, 32))
        self.toolbar.setMovable(False)
        self.toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.addToolBar(self.toolbar)

        # Меню гри
        gameMenu = self.menuBar().addMenu("&Game")

        # --- Нова Гра ---
        newGameAction = QAction(QIcon("icons\\new_game.png"), "New Game", self)
        newGameAction.setStatusTip("Start a new game")
        newGameAction.triggered.connect(self.startNewGame)
        gameMenu.addAction(newGameAction)
        self.toolbar.addAction(newGameAction)

        gameMenu.addSeparator()

        # --- Здатися ---
        giveUpAction = QAction("Give Up", self)
        giveUpAction.setStatusTip("Show the secret number")
        giveUpAction.triggered.connect(self.giveUp)
        gameMenu.addAction(giveUpAction)

        gameMenu.addSeparator()

        # --- Вихід з програми ---
        quitAction = QAction(QIcon("icons\\logout.png"), "Exit", self)
        quitAction.triggered.connect(self.close)
        gameMenu.addAction(quitAction)
        self.toolbar.addAction(quitAction)

        # Меню довідки
        helpMenu = self.menuBar().addMenu("&Help")

        # --- Про програму ---
        aboutFile = "textFiles\\about.txt"
        aboutAction = QAction("About", self)
        aboutAction.triggered.connect(lambda: showTextDialog("About", aboutFile))
        helpMenu.addAction(aboutAction)

        helpMenu.addSeparator()

        # --- Правила гри ---
        rulesFile = "textFiles\\rules.txt"
        rullesAction = QAction("Rules", self)
        rullesAction.triggered.connect(lambda: showTextDialog("Rules", rulesFile))
        helpMenu.addAction(rullesAction)

        # Відображення текстового діалогового вікна (About / Rules)
        def showTextDialog(title, filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    text = f.read()
            except Exception as e:
                text = f"Failed to load file:\n{e}"
    
            msg = QMessageBox(self)
            msg.setWindowTitle(title)
            msg.setText(text)
            msg.setStyleSheet("QLabel {min-width: 700px}")
            msg.setIcon(QMessageBox.Icon.NoIcon)
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
    
    # Створення секції введення числа (поле вводу та кнопка)
    def createInputSection(self):
        layout = QHBoxLayout()
        label = QLabel("Input:")
        self.inputLine = QLineEdit()
        self.inputLine.setMaxLength(4)          # Обмеження довжини введення до 4 символів
        self.inputLine.setInputMask("0000")     # Дозволяє вводити лише цифри

        self.button = QPushButton("OK")
        self.button.setShortcut("Return")
        
        self.button.setIcon(QIcon("icons\\enter.png"))
        self.button.clicked.connect(self.buttonCommand)
        layout.addWidget(label)
        layout.addWidget(self.inputLine)
        layout.addWidget(self.button)

        return layout

    # Створення таблиці для відображення спроб гравця та результатів
    def createTableSection(self):
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["#", "Guess", "Result"])

        self.table.setColumnWidth(0, 40)

        # Заборона редагування на налаштування відображення таблиці
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setFixedHeight(400)

        return self.table
    
    # Зчитує введене число користувача та передає його
    # у логіку гри для отримання результату
    def getAttempt(self):
        guess = self.inputLine.text()
        value = makeAttempt(guess)
        return guess, value
    
    # Обробляє результат спроби: показує повідомлення про помилку або перемого
    def handleAttempt(self, value):
        if value < 0:
            self.statusBar().showMessage("Error: Invalid input", 2000)
            return False

        if value == 40:
            self.statusBar().showMessage("You win :)")
            self.timer.stop()
            self.inputLine.setEnabled(False)
            self.button.setEnabled(False)

        return True

    # Додає новой рядок у таблицю зі спробою користувача та результатом 
    def addRowToTable(self, guess, value):
        result = f"{value // 10}A{value % 10}B"
    
        row = self.table.rowCount()
        self.table.insertRow(row)
    
        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.setItem(row, 1, QTableWidgetItem(guess))
        self.table.setItem(row, 2, QTableWidgetItem(result))
    
        for col in range(3):
            self.table.item(row, col).setTextAlignment(Qt.AlignCenter)
    
        self.table.scrollToBottom()
    
    # Обробляє спробу користувача, у разі успіху, додає спробу та результат у таблицю
    def setTableSection(self):
        guess, value = self.getAttempt()

        if not self.handleAttempt(value):
            return False

        self.addRowToTable(guess, value)
        return True

    # Створення панелі з чекбоксами для допоміжних позначок гравця
    def createPanel(self):
        widget = QWidget()
        grid = QGridLayout(widget)
        grid.setContentsMargins(4, 4, 4, 4)
        grid.setHorizontalSpacing(6)
        grid.setVerticalSpacing(6)

        for row in range(10):
            # Чекбокс для позначення використання цифри
            cb_left = QCheckBox()
            self.checkboxes.append(cb_left)
            grid.addWidget(cb_left, row, 0, Qt.AlignmentFlag.AlignCenter)

            # Мітка з цифрою
            lbl = QLabel(str(row))
            lbl.setFixedSize(22, 22)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(
                "background-color: #e6e6e6;"
                "border: 1px solid #a0a0a0;"
            )
            grid.addWidget(lbl, row, 1)

            # Чекбокси для можливих позицій цифри у секретному числі
            for col in range(4):
                cb = QCheckBox()
                self.checkboxes.append(cb)
                grid.addWidget(cb, row, col + 2, Qt.AlignmentFlag.AlignCenter)

        return widget

    # Створення нижньої панелі з двома сітками чекбоксів
    def createBottomGrid(self):
        frame = QFrame()
        main_h_layout = QHBoxLayout(frame)
        main_h_layout.setContentsMargins(0, 0, 0, 0)
        main_h_layout.setSpacing(6)

         # Ліва та права панелі з чекбоксами
        left_panel = self.createPanel()
        right_panel = self.createPanel()

        # Вертикальний розділювач між панелями
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)

        # Додавання панелей до основного layout
        main_h_layout.addWidget(left_panel)
        main_h_layout.addWidget(separator)
        main_h_layout.addWidget(right_panel)

        return frame
    
    # Обробляє завершення гри у разі здачі гравця та відображає секретне число
    def giveUp(self):
        self.inputLine.setEnabled(False)
        self.button.setEnabled(False)
        self.timer.stop()

        secret = getSecret()
        self.statusBar().showMessage("You lose :(")

        msg = QMessageBox(self)
        msg.setWindowTitle("You lose :(")
        msg.setText(f"The secret was: {secret}")
        msg.setIcon(QMessageBox.Icon.NoIcon)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    # Обробка події натискання кнопки
    def buttonCommand(self):
        isValid = self.setTableSection()
        if isValid and self.startTime is None:
            self.startTimer()
        self.inputLine.clear()

    # Ініціалізує нову гру: скидає стан інтерфейсу та генерує нове секретне число
    def startNewGame(self):
        self.inputLine.setEnabled(True)
        self.button.setEnabled(True)
        generateNewSecret()
        self.table.setRowCount(0)
        self.inputLine.clear()

        for cb in self.checkboxes:
            cb.setChecked(False)

        self.startTime = None
        self.timer.stop()

        self.leftLabel.setText("Time: 00:00")
        self.statusBar().showMessage("New game started", 3000)

# Точка входу в програму: ініціалізація застосунку та запуск головного вікна
def main():
    # Налаштування ідентифікатора програми для Windows
    myappid = 'bullsandcows.gui'
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("icons\\logo.png"))

    window = Window()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()