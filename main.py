import tkinter as tk
from tkinter import messagebox

# =====================================================================
# IMPORTS (استيراد موديولات التيم حسب كل تاسك)
# =====================================================================
import domino                                      # Task 1: Tiles & Deck
from deck import Deck                              # Task 1: Tiles & Deck
from player import Player                          # Task 1: Tiles & Deck
from board import Board                            # Task 2: Board & Legal Moves
from game_engine import GameEngine                 # Task 3: Game Engine & Scoring
from ai_player import AIPlayer                     # Task 4: AI Brain
from gui_render import DominoTkinterRenderer       # Task 5: GUI Rendering
from gui_input import DominoInputHandler           # Task 6: GUI Interaction + Main


# =====================================================================
# COMPATIBILITY ADAPTER (جسر الربط بين Task 2 و Task 3)
# =====================================================================
if not hasattr(domino, "Move"):
    class Move:
        """يمثل نقلة دومينو (القطعة + الاتجاه) للتوافق مع محرك اللعبة"""
        def __init__(self, tile, side=None):
            self.tile, self.side = tile, side

        def __eq__(self, other):
            if isinstance(other, tuple) and len(other) == 2:
                return self.tile == other[0] and self.side == other[1]
            return hasattr(other, "tile") and self.tile == other.tile and self.side == getattr(other, "side", None)

    domino.Move = Move

Board.chain = property(lambda self: self.tiles)
Board.ends = Board.get_ends
_orig_place = Board.place
Board.place = lambda self, t, s=None: _orig_place(self, t.tile, t.side or "right") if hasattr(t, "tile") else _orig_place(self, t, s)


# =====================================================================
# MAIN GAME CONTROLLER (Clean & Documented)
# =====================================================================
class DominoGameController:
    """الكنترولر الرئيسي الذي يربط واجهة المستخدم بمحرك اللعبة وباقي الموديولات"""

    # -----------------------------------------------------------------
    # TASK 1: Tiles & Deck (domino.py, deck.py, player.py)
    # -----------------------------------------------------------------
    @property
    def player_hand(self):
        """[Task 1] إرجاع قائمة قطع الدومينو الموجودة في إيد اللاعب"""
        return self.player.hand

    def draw_from_boneyard(self):
        """[Task 1] سحب قطعة واحدة من الـ Boneyard وإضافتها لإيد اللاعب"""
        tile = self.deck.draw() if self.deck.size() > 0 else None
        if tile:
            self.player.add(tile)
        return tile

    # -----------------------------------------------------------------
    # TASK 2: Board & Legal Moves (board.py)
    # -----------------------------------------------------------------
    def board_is_empty(self):
        """[Task 2] التحقق مما إذا كانت الطاولة (Board) فارغة"""
        return not self.board.tiles

    def get_board_ends(self):
        """[Task 2] إرجاع الرقمين المفتوحين على طرفي الطاولة (يمين وشمال)"""
        return self.board.get_ends()

    def is_valid_move(self, tile):
        """[Task 2] فحص صلاحية لعب قطعة معينة على أحد طرفي الطاولة"""
        return self.board_is_empty() or self.board.can_play(tile, "left") or self.board.can_play(tile, "right")

    def has_any_valid_move(self, hand):
        """[Task 2] التحقق من وجود أي حركة قانونية متاحة في يد اللاعب أو الكمبيوتر"""
        return bool(hand) if self.board_is_empty() else self.board.has_move(hand)

    def place_tile_on_board(self, tile, side):
        """[Task 2] وضع القطعة على الطاولة في الاتجاه المحدد مع قلبها تلقائياً عند الحاجة"""
        return self.board.place(tile, side.lower())

    # -----------------------------------------------------------------
    # TASK 3: Game Engine & Scoring (game_engine.py)
    # -----------------------------------------------------------------
    def reset_game(self):
        """[Task 3] تهيئة جولة جديدة، توزيع 7 قطع لكل لاعب، وتحديد البادئ بأعلى Double"""
        self.board = Board()
        self.engine = GameEngine(self.board)
        self.deck = self.engine.deck
        self.player, self.ai_entity = self.engine.players

        self.ai_brain = AIPlayer("Computer")
        self.ai_brain.hand = self.ai_entity.hand

        self.selected_idx = None
        self.game_over = False
        self.pass_count = 0

        if self.engine.current == 0:
            self.switch_turn("PLAYER", "AI played highest tile! Your turn.")
        else:
            self.switch_turn("AI", "You played highest tile! AI is thinking...")

    def switch_turn(self, next_turn, message):
        """[Task 3] إدارة الأدوار وتبديل الدور بين اللاعب والكمبيوتر"""
        self.turn = next_turn
        self.status_msg = message
        self.refresh_ui()
        if next_turn == "AI" and not self.game_over:
            self.root.after(600, self.run_ai_turn)

    def _finish_round(self, status_msg, popup_msg):
        """[Task 3] إنهاء الجولة وتحديث الواجهة وإظهار رسالة الفائز والنقاط"""
        self.game_over = True
        self.status_msg = status_msg
        self.refresh_ui()
        messagebox.showinfo("Round Over", popup_msg)
        return True

    def check_round_end(self):
        """[Task 3] فحص نهاية اللعبة (Domino أو Blocked) وحساب النقاط وتحديد الفائز"""
        # 1. حالة الـ Domino (تفريغ اليد بالكامل)
        if self.player.count() == 0:
            pts = self.ai_entity.total_pips()
            self.player_score += pts
            return self._finish_round(
                f"DOMINO! You won +{pts} points!",
                f"You Won the Round!\n+{pts} points added to your score."
            )

        if self.ai_entity.count() == 0:
            pts = self.player.total_pips()
            self.ai_score += pts
            return self._finish_round(
                f"DOMINO! AI won +{pts} points!",
                f"AI Won the Round!\n+{pts} points added to AI."
            )

        # 2. حالة الـ Blocked (تمرير الدور مرتين متتاليتين)
        if self.pass_count >= 2:
            p_pips, ai_pips = self.player.total_pips(), self.ai_entity.total_pips()
            if p_pips < ai_pips:
                pts = ai_pips - p_pips
                self.player_score += pts
                return self._finish_round(
                    f"BLOCKED! You win +{pts} pts ({p_pips} vs {ai_pips})",
                    f"Game Blocked!\nYour pips: {p_pips} | AI pips: {ai_pips}\nYou win +{pts} points!"
                )
            if ai_pips < p_pips:
                pts = p_pips - ai_pips
                self.ai_score += pts
                return self._finish_round(
                    f"BLOCKED! AI wins +{pts} pts ({ai_pips} vs {p_pips})",
                    f"Game Blocked!\nYour pips: {p_pips} | AI pips: {ai_pips}\nAI wins +{pts} points!"
                )
            return self._finish_round(
                f"BLOCKED! Draw ({p_pips} vs {ai_pips})",
                f"Game Blocked in a Tie! ({p_pips} pips each)"
            )

        return False

    # -----------------------------------------------------------------
    # TASK 4: AI Brain (ai_player.py, heuristic.py)
    # -----------------------------------------------------------------
    def run_ai_turn(self):
        """[Task 4] تنفيذ دور الكمبيوتر: السحب عند الحاجة وتقييم الحركات لاختيار أفضل قرار"""
        if self.game_over or self.turn != "AI":
            return

        self.ai_brain.hand = self.ai_entity.hand
        while not self.has_any_valid_move(self.ai_brain.hand) and self.deck.size() > 0:
            if not self.ai_brain.draw_from_deck(self.deck, 1):
                break

        move = self.ai_brain.choose_move(self.board, self.deck.size())
        if move is None:
            self.pass_count += 1
            if not self.check_round_end():
                self.switch_turn("PLAYER", "AI had no moves and passed. Your turn!")
            return

        tile, side = move
        self.place_tile_on_board(tile, side)
        self.ai_entity.remove(tile)
        self.pass_count = 0

        if not self.check_round_end():
            self.switch_turn("PLAYER", f"AI played [{tile.left}|{tile.right}] on {side.upper()}. Your turn!")

    # -----------------------------------------------------------------
    # TASK 5: GUI Rendering (gui_render.py / assets)
    # -----------------------------------------------------------------
    def refresh_ui(self):
        """[Task 5] تحديث رسم الطاولة، إيد اللاعب والكمبيوتر، الـ Boneyard والـ Score"""
        self.renderer.render_frame({
            "board": self.board.tiles,
            "player_hand": self.player_hand,
            "ai_count": self.ai_entity.count(),
            "selected_idx": self.selected_idx,
            "status_msg": self.status_msg,
            "player_score": self.player_score,
            "ai_score": self.ai_score,
            "boneyard_count": self.deck.size(),
        })
        self.input_handler.bind_player_tiles(len(self.player_hand))

    # -----------------------------------------------------------------
    # TASK 6: GUI Interaction + Main (gui_input.py, main.py)
    # -----------------------------------------------------------------
    def __init__(self, root):
        """[Task 6] تهيئة النافذة الرئيسية وربط أحداث الماوس والأزرار باللعبة"""
        self.root = root
        self.player_score = 0
        self.ai_score = 0
        self.renderer = DominoTkinterRenderer(self.root)
        self.input_handler = DominoInputHandler(self.renderer, self)
        self.reset_game()

    def select_player_tile(self, idx):
        """[Task 6] تحديد قطعة من إيد اللاعب أو إلغاء تحديدها عند الضغط عليها"""
        if self.selected_idx == idx:
            self.selected_idx = None
            self.status_msg = "Selection cleared. Pick a tile."
        else:
            self.selected_idx = idx
            tile = self.player_hand[idx]
            self.status_msg = f"Selected [{tile.left}|{tile.right}]. Click it again to play!"
        self.refresh_ui()

    def play_player_tile(self, idx, side):
        """[Task 6] تنفيذ نقلة اللاعب بعد اختيار القطعة والجهة أو إظهار رسالة خطأ"""
        tile = self.player_hand[idx]
        if not self.place_tile_on_board(tile, side):
            self.input_handler.show_error("Cannot place this tile there!")
            return

        self.player.remove(tile)
        self.selected_idx = None
        self.pass_count = 0

        if not self.check_round_end():
            self.switch_turn("AI", "AI is thinking...")

    def handle_draw_or_pass(self):
        """[Task 6] التعامل مع الضغط على زرار Draw/Pass أو كومة السحب"""
        self.selected_idx = None
        drawn_tile = self.draw_from_boneyard()
        if drawn_tile:
            self.status_msg = f"You drew [{drawn_tile.left}|{drawn_tile.right}]."
            self.refresh_ui()
        else:
            self.pass_count += 1
            if not self.check_round_end():
                self.switch_turn("AI", "Boneyard empty — You passed! AI's turn...")


# =====================================================================
# ENTRY POINT
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = DominoGameController(root)
    root.mainloop()