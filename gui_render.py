import tkinter as tk
from tkinter import messagebox

BG_TABLE, BG_HUD = "#185c37", "#0f4126"
TILE_FACE, TILE_BACK, TILE_INNER = "#f8f6f0", "#e8dfc8", "#c8b99e"
BORDER_DARK, GOLD, WHITE = "#2b2620", "#ffd700", "#f0f0f0"
PIP_BLACK, PIP_RED = "#141414", "#b41e1e"


class DominoTkinterRenderer:
    def __init__(self, root):
        self.root = root
        self.root.title("Domino AI Project")
        self.root.geometry("1100x700")
        self.root.resizable(False, False)
        self.tile_w, self.tile_h = 46, 92

        self.board_canvas = tk.Canvas(root, width=890, height=700, bg=BG_TABLE, highlightthickness=0)
        self.board_canvas.pack(side="left", fill="both", expand=True)

        self.hud_frame = tk.Frame(root, width=210, height=700, bg=BG_HUD, highlightbackground=GOLD, highlightthickness=2)
        self.hud_frame.pack(side="right", fill="y")
        self.hud_frame.pack_propagate(False)

        self._setup_hud()

    def _unpack_tile(self, tile):
        return (tile.left, tile.right) if hasattr(tile, "left") else (tile[0], tile[1])

    def _setup_hud(self):
        tk.Label(self.hud_frame, text="SCORE", font=("Arial", 18, "bold"), fg=GOLD, bg=BG_HUD).pack(pady=(30, 5))
        self.lbl_player_score = tk.Label(self.hud_frame, text="You: 0", font=("Arial", 15, "bold"), fg=WHITE, bg=BG_HUD)
        self.lbl_player_score.pack(anchor="w", padx=25)
        self.lbl_ai_score = tk.Label(self.hud_frame, text="AI: 0", font=("Arial", 15, "bold"), fg=WHITE, bg=BG_HUD)
        self.lbl_ai_score.pack(anchor="w", padx=25, pady=(5, 20))

        tk.Label(self.hud_frame, text="BONEYARD", font=("Arial", 18, "bold"), fg=GOLD, bg=BG_HUD).pack(pady=(5, 2))
        self.lbl_boneyard = tk.Label(self.hud_frame, text="Tiles Left: 14", font=("Arial", 14, "bold"), fg=WHITE, bg=BG_HUD)
        self.lbl_boneyard.pack(anchor="w", padx=25, pady=(0, 10))

        self.boneyard_canvas = tk.Canvas(self.hud_frame, width=170, height=180, bg=BG_HUD, highlightthickness=0, cursor="hand2")
        self.boneyard_canvas.pack(pady=5)

        btn_style = {"font": ("Arial", 13, "bold"), "fg": WHITE, "width": 15, "height": 2, "cursor": "hand2"}
        self.btn_draw = tk.Button(self.hud_frame, text="Draw / Pass", bg="#d28c28", **btn_style)
        self.btn_draw.place(x=22, y=500)
        self.btn_new = tk.Button(self.hud_frame, text="New Game", bg="#3c82b4", **btn_style)
        self.btn_new.place(x=22, y=570)

    def draw_tile_back(self, canvas, x, y, w=38, h=76, tag=""):
        canvas.create_rectangle(x + 3, y + 3, x + w + 3, y + h + 3, fill="#082615", outline="", tags=tag)
        canvas.create_rectangle(x, y, x + w, y + h, fill=TILE_BACK, outline=BORDER_DARK, width=2, tags=tag)
        canvas.create_rectangle(x + 5, y + 5, x + w - 5, y + h - 5, outline=TILE_INNER, width=1, tags=tag)

    def draw_boneyard_pile(self, count):
        self.boneyard_canvas.delete("all")
        if count <= 0:
            self.boneyard_canvas.create_text(85, 85, text="EMPTY", fill="#7fa891", font=("Arial", 14, "bold"))
            return
        for i in range(count):
            row, col = divmod(i, 4)
            self.draw_tile_back(self.boneyard_canvas, 12 + col * 36 + row * 3, 10 + row * 28, w=32, h=64)

    def draw_pips(self, x, y, w, h, val, vertical=True, tag=""):
        if val == 0:
            return
        cx, cy, dx, dy = x + w / 2, y + h / 2, w / 4, h / 4
        color = PIP_RED if val == 6 else PIP_BLACK
        pos = {
            "c": (cx, cy), "tl": (cx - dx, cy - dy), "tr": (cx + dx, cy - dy),
            "bl": (cx - dx, cy + dy), "br": (cx + dx, cy + dy), "ml": (cx - dx, cy),
            "mr": (cx + dx, cy), "tm": (cx, cy - dy), "bm": (cx, cy + dy)
        }
        pips = {
            1: ["c"], 2: ["tl", "br"], 3: ["tl", "c", "br"], 4: ["tl", "tr", "bl", "br"],
            5: ["tl", "tr", "c", "bl", "br"],
            6: ["tl", "tr", "ml", "mr", "bl", "br"] if vertical else ["tl", "tm", "tr", "bl", "bm", "br"]
        }
        for k in pips.get(val, []):
            px, py = pos[k]
            self.board_canvas.create_oval(px - 4, py - 4, px + 4, py + 4, fill=color, outline=color, tags=tag)

    def draw_tile(self, x, y, left, right, vertical=True, selected=False, tag=""):
        w, h = (self.tile_w, self.tile_h) if vertical else (self.tile_h, self.tile_w)
        self.board_canvas.create_rectangle(x + 3, y + 3, x + w + 3, y + h + 3, fill="#082615", outline="", tags=tag)
        self.board_canvas.create_rectangle(x, y, x + w, y + h, fill=TILE_FACE, outline=GOLD if selected else BORDER_DARK, width=3 if selected else 2, tags=tag)

        if vertical:
            self.board_canvas.create_line(x + 4, y + h / 2, x + w - 4, y + h / 2, fill=BORDER_DARK, width=2, tags=tag)
            self.draw_pips(x, y, w, h / 2, left, True, tag)
            self.draw_pips(x, y + h / 2, w, h / 2, right, True, tag)
        else:
            self.board_canvas.create_line(x + w / 2, y + 4, x + w / 2, y + h - 4, fill=BORDER_DARK, width=2, tags=tag)
            self.draw_pips(x, y, w / 2, h, left, False, tag)
            self.draw_pips(x + w / 2, y, w / 2, h, right, False, tag)

    def draw_board_with_wrap(self, board_tiles):
        curr_x, curr_y = 80, 200
        for tile in board_tiles:
            left, right = self._unpack_tile(tile)
            is_dbl = left == right
            w, h = (self.tile_w, self.tile_h) if is_dbl else (self.tile_h, self.tile_w)
            if curr_x + w > 820:
                curr_x, curr_y = 80, curr_y + 110
            self.draw_tile(curr_x, curr_y if is_dbl else curr_y + (self.tile_h - h) / 2, left, right, is_dbl)
            curr_x += w + 5

    def draw_hands(self, player_hand, ai_count, selected_idx=None, on_tile_click_callback=None):
        self.board_canvas.create_text(445, 14, text="AI OPPONENT", fill="#d9e8df", font=("Arial", 10, "bold"))
        start_ai_x = (890 - ai_count * 48) / 2
        for i in range(ai_count):
            self.draw_tile_back(self.board_canvas, start_ai_x + i * 48, 32)

        start_p_x = (890 - len(player_hand) * (self.tile_w + 10)) / 2
        for idx, tile in enumerate(player_hand):
            left, right = self._unpack_tile(tile)
            is_sel = idx == selected_idx
            tag = f"player_tile_{idx}"
            self.draw_tile(start_p_x + idx * (self.tile_w + 10), 542 if is_sel else 560, left, right, True, is_sel, tag)
            if on_tile_click_callback:
                self.board_canvas.tag_bind(tag, "<Button-1>", lambda e, i=idx: on_tile_click_callback(i))

    def render_frame(self, game_state, on_tile_click_callback=None):
        self.board_canvas.delete("all")
        self.draw_board_with_wrap(game_state["board"])
        self.draw_hands(game_state["player_hand"], game_state["ai_count"], game_state.get("selected_idx"), on_tile_click_callback)
        self.board_canvas.create_text(445, 520, text=game_state.get("status_msg", ""), fill=GOLD, font=("Arial", 13, "bold"))
        self.lbl_player_score.config(text=f"You: {game_state['player_score']}")
        self.lbl_ai_score.config(text=f"AI: {game_state['ai_score']}")
        self.lbl_boneyard.config(text=f"Tiles Left: {game_state['boneyard_count']}")
        self.draw_boneyard_pile(game_state["boneyard_count"])

    def show_warning(self, title, message):
        messagebox.showwarning(title, message)
