"""
GIAO DIỆN ĐỒ HỌA (GUI) CHƠI CỜ CARO - SỬ DỤNG TKINTER
Cộng tác với caro.py (logic game)
"""

import time
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from Caro import (
    Player, GameState, Board, GameRules, Evaluator,
    MinimaxAI, AlphaBetaAI, SearchTimeout,
    BOARD_SIZE, HUMAN_SYMBOL, COMPUTER_SYMBOL, EMPTY_SYMBOL
)


class CaroGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Cờ Caro AI - Minimax & Alpha-Beta")
        self.root.resizable(False, False)
        
        # Biến cấu hình trò chơi
        self.board = Board(BOARD_SIZE)
        self.cell_size = 60
        self.is_human_turn = True
        self.game_over = False
        self.last_move = None
        
        # Mặc định cấu hình AI
        self.ai_type_var = tk.StringVar(value="alphabeta")
        self.depth_var = tk.IntVar(value=4)
        self.ai = None
        self.update_ai_instance()

        self.setup_ui()
        self.draw_board_grid()

    def update_ai_instance(self):
        """Cập nhật lại đối tượng AI khi người dùng thay đổi cấu hình"""
        depth = self.depth_var.get()
        if self.ai_type_var.get() == "minimax":
            self.ai = MinimaxAI(max_depth=depth)
        else:
            self.ai = AlphaBetaAI(max_depth=depth, time_limit=None)

    def setup_ui(self):
        """Thiết lập bố cục giao diện"""
        # --- Khung Điều Khiển (Top) ---
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(side=tk.TOP, fill=tk.X)

        # Nút Chơi Lại
        btn_new = ttk.Button(control_frame, text="Chơi Lại", command=self.reset_game)
        btn_new.grid(row=0, column=0, padx=5)

        # Chọn Thuật toán
        ttk.Label(control_frame, text="AI Mode:").grid(row=0, column=1, padx=(15, 2))
        ai_combo = ttk.Combobox(control_frame, textvariable=self.ai_type_var, 
                                values=["minimax", "alphabeta"], state="readonly", width=10)
        ai_combo.grid(row=0, column=2, padx=5)
        ai_combo.bind("<<ComboboxSelected>>", lambda e: self.update_ai_instance())

        # Chọn Độ sâu
        ttk.Label(control_frame, text="Độ sâu:").grid(row=0, column=3, padx=(15, 2))
        depth_combo = ttk.Combobox(control_frame, textvariable=self.depth_var, 
                                   values=[2, 3, 4], state="readonly", width=5)
        depth_combo.grid(row=0, column=4, padx=5)
        depth_combo.bind("<<ComboboxSelected>>", lambda e: self.update_ai_instance())

        # --- Khung Trạng thái (Middle) ---
        status_frame = ttk.Frame(self.root)
        status_frame.pack(side=tk.TOP, fill=tk.X, pady=5)
        
        self.lbl_status = tk.Label(status_frame, text="Lượt của bạn (X)", font=("Arial", 12, "bold"), fg="#CC0000")
        self.lbl_status.pack()

        # --- Khung Bàn cờ Canvas (Bottom) ---
        canvas_size = BOARD_SIZE * self.cell_size
        self.canvas = tk.Canvas(self.root, width=canvas_size, height=canvas_size, bg="#E6C280", cursor="hand2")
        self.canvas.pack(padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.handle_click)

    def draw_board_grid(self):
        """Vẽ các đường kẻ ô bàn cờ"""
        self.canvas.delete("all")
        size = BOARD_SIZE * self.cell_size
        
        # Vẽ lưới
        for i in range(BOARD_SIZE + 1):
            coord = i * self.cell_size
            # Đường ngang
            self.canvas.create_line(0, coord, size, coord, fill="#8B5A2B", width=2)
            # Đường dọc
            self.canvas.create_line(coord, 0, coord, size, fill="#8B5A2B", width=2)

    def reset_game(self):
        """Khởi tạo lại ván mới"""
        self.board = Board(BOARD_SIZE)
        self.game_over = False
        self.is_human_turn = True
        self.last_move = None
        self.update_ai_instance()
        self.draw_board_grid()
        self.lbl_status.config(text="Lượt của bạn (X)", fg="#CC0000")
        Evaluator.clear_cache()

    def handle_click(self, event):
        """Xử lý sự kiện click chuột của người chơi"""
        if self.game_over or not self.is_human_turn:
            return

        col = event.x // self.cell_size
        row = event.y // self.cell_size

        if self.board.is_valid_move(row, col):
            # 1. Lưu lại tọa độ cũ để xóa viền
            old_last_move = self.last_move
            self.last_move = (row, col)

            # 2. Cập nhật logic cờ
            self.board.make_move(row, col, Player.HUMAN)
            
            # 3. Vẽ lại quân cũ của AI để tẩy đi viền Highlight
            if old_last_move:
                r_old, c_old = old_last_move
                player_old = self.board.grid[r_old][c_old]
                self.draw_piece(r_old, c_old, player_old)

            # 4. Vẽ quân X mới của người chơi (Sẽ tự có viền highlight)
            self.draw_piece(row, col, Player.HUMAN)
            
            # Kiểm tra trạng thái ván cờ sau nước của người
            state = GameRules.get_game_state(self.board, (row, col))
            if state != GameState.ONGOING:
                self.process_game_over(state)
                return

            # Chuyển lượt sang máy
            self.is_human_turn = False
            self.lbl_status.config(text="🤖 Máy đang suy nghĩ...", fg="#0066CC")
            
            # Sử dụng luồng (Thread) để giao diện không bị treo
            threading.Thread(target=self.ai_think_thread, daemon=True).start()
    def ai_think_thread(self):
        """Luồng tính toán nước đi cho AI"""
        start_time = time.time()
        best_move, eval_value = self.ai.find_best_move(self.board)
        elapsed_time = time.time() - start_time
        
        # Đẩy việc cập nhật UI trở lại luồng chính của Tkinter
        self.root.after(0, self.apply_ai_move, best_move, eval_value, elapsed_time)

    def apply_ai_move(self, best_move, eval_value, elapsed_time):
        """Cập nhật nước đi của AI lên giao diện"""
        if best_move is None:
            self.process_game_over(GameState.DRAW)
            return

        row, col = best_move
        self.board.make_move(row, col, Player.COMPUTER)
        
        # Xóa đánh dấu nước đi cũ, cập nhật nước đi mới
        old_last_move = self.last_move
        self.last_move = (row, col)
        
        if old_last_move:
            # Vẽ lại quân cũ để mất viền highlight
            r_old, c_old = old_last_move
            player_old = self.board.grid[r_old][c_old]
            self.draw_piece(r_old, c_old, player_old)

        self.draw_piece(row, col, Player.COMPUTER)

        # In thông tin thống kê ra console để quan sát
        print(f"AI đánh: ({row}, {col}) | Điểm: {eval_value} | Thời gian: {elapsed_time:.3f}s | Trạng thái duyệt: {self.ai.nodes_explored}")

        # Kiểm tra máy thắng/hòa
        state = GameRules.get_game_state(self.board, (row, col))
        if state != GameState.ONGOING:
            self.process_game_over(state)
        else:
            self.is_human_turn = True
            self.lbl_status.config(text="Lượt của bạn (X)", fg="#CC0000")

    def draw_piece(self, row, col, player):
        """Vẽ quân X hoặc O vào ô chỉ định"""
        pad = 12  # Khoảng cách từ viền ô đến quân cờ
        x1 = col * self.cell_size + pad
        y1 = row * self.cell_size + pad
        x2 = (col + 1) * self.cell_size - pad
        y2 = (row + 1) * self.cell_size - pad

        # Xóa khu vực bên trong ô trước khi vẽ lại
        self.canvas.create_rectangle(col * self.cell_size + 2, row * self.cell_size + 2,
                                     (col + 1) * self.cell_size - 2, (row + 1) * self.cell_size - 2,
                                     fill="#E6C280", outline="")

        # Nếu là nước đi mới nhất -> Vẽ nền highlight nhẹ
        if self.last_move == (row, col):
            self.canvas.create_rectangle(col * self.cell_size + 2, row * self.cell_size + 2,
                                         (col + 1) * self.cell_size - 2, (row + 1) * self.cell_size - 2,
                                         fill="#FFF8DC", outline="#FF8C00", width=2)

        if player == Player.HUMAN:
            # Vẽ chữ X màu Đỏ
            self.canvas.create_line(x1, y1, x2, y2, fill="#CC0000", width=4, capstyle=tk.ROUND)
            self.canvas.create_line(x1, y2, x2, y1, fill="#CC0000", width=4, capstyle=tk.ROUND)
        elif player == Player.COMPUTER:
            # Vẽ hình Tròn O màu Xanh
            self.canvas.create_oval(x1, y1, x2, y2, outline="#0066CC", width=4)

    def process_game_over(self, state):
        """Xử lý khi kết thúc ván cờ"""
        self.game_over = True
        if state == GameState.HUMAN_WIN:
            self.lbl_status.config(text="🎉 CHÚC MỪNG! BẠN ĐÃ THẮNG!", fg="#009900")
            messagebox.showinfo("Kết quả", "Chúc mừng! Bạn đã chiến thắng máy tính!")
        elif state == GameState.COMPUTER_WIN:
            self.lbl_status.config(text="🤖 MÁY TÍNH THẮNG!", fg="#CC0000")
            messagebox.showinfo("Kết quả", "Rất tiếc! Máy tính đã chiến thắng.")
        else:
            self.lbl_status.config(text="🤝 VÁN CỜ HÒA!", fg="#333333")
            messagebox.showinfo("Kết quả", "Ván cờ kết thúc với kết quả hòa!")


# ============================================================================
# CHƯƠNG TRÌNH CHÍNH
# ============================================================================

def main():
    root = tk.Tk()
    app = CaroGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
