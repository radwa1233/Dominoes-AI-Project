import tkinter as tk
from tkinter import messagebox


class DominoInputHandler:
    """
    Task 6: GUI Input & Interaction Handler (Tkinter)
    المسؤول عن ربط ضغطات الماوس على قطع اللاعب، الأزرار، وكومة السحب
    """

    def __init__(self, renderer, controller):
        self.renderer = renderer
        self.controller = controller
        #استدعيناها هنا ع اول ما اشغل الكلاس  تربط الازرار والرسمه  بدوال التشغيل بتاعتهم 
        self.bind_static_controls()

    def bind_static_controls(self):
        """ربط الأزرار الثابتة وكومة السحب بدوال التحكم"""
        self.renderer.btn_draw.config(command=self.on_draw_or_pass_clicked)
        self.renderer.btn_new.config(command=self.on_new_game_clicked)
        # commandعلشان الكومه دي تعتبر مش زرار تعتبر رسمه معندهاش خاصيه ال 
        # on_draw_or_pass_clickedفاحنا هنقولها اسمعي لو حد عمل عليكي كليك شمال روحي نفذي داله 
        self.renderer.boneyard_canvas.bind("<Button-1>", lambda event: self.on_draw_or_pass_clicked())

    def bind_player_tiles(self, hand_size):
        """ربط كل قطعة في إيد اللاعب بحدث الضغط بالماوس"""
        for idx in range(hand_size):
            tile_tag = f"player_tile_{idx}"
            self.renderer.board_canvas.tag_bind(
                tile_tag,
                "<Button-1>",
                lambda event, tile_idx=idx: self.on_tile_clicked(tile_idx),
            )

    def _unpack_tile(self, tile):
        """استخراج قيمتي البلاطة سواء كانت Object من كلاس Domino أو Tuple"""
        return (tile.left, tile.right) if hasattr(tile, "left") else (tile[0], tile[1])

    def on_tile_clicked(self, idx):
        """التعامل مع ضغطة اللاعب على قطعة من إيده"""
        if self.controller.game_over or self.controller.turn != "PLAYER":
            self.show_error("Wait for your turn!")
            return

        # لو القطعة متعلمة أصلاً -> نلعبها
        if self.controller.selected_idx == idx:
            tile = self.controller.player_hand[idx]
            if not self.controller.is_valid_move(tile):
                left, right = self._unpack_tile(tile)
                self.show_error(f"Tile [{left}|{right}] doesn't match the board ends!")
                return

            side = self.resolve_play_side(tile)
            if side:
                self.controller.play_player_tile(idx, side)
        else:
            # تحديد القطعة لأول مرة
            self.controller.select_player_tile(idx)

    def resolve_play_side(self, tile):
        """تحديد جهة اللعب (يمين أو شمال) وسؤال اللاعب لو القطعة تنفع في الطرفين"""
        if not self.controller.board_is_empty():
            left_end, right_end = self.controller.get_board_ends()
            t_left, t_right = self._unpack_tile(tile)

            can_left = left_end in (t_left, t_right)
            can_right = right_end in (t_left, t_right)

            if can_left and can_right and left_end != right_end:
                choice = messagebox.askyesno(
                    "Choose Side",
                    f"Play [{t_left}|{t_right}] on the LEFT end ({left_end})?\n\n"
                    f"• Yes = Left ({left_end})\n"
                    f"• No = Right ({right_end})",
                )
                return "LEFT" if choice else "RIGHT"

            return "RIGHT" if can_right else "LEFT"

        return "RIGHT"

    def on_draw_or_pass_clicked(self):
        """التعامل مع الضغط على زرار Draw/Pass أو كومة السحب"""
        if self.controller.game_over or self.controller.turn != "PLAYER":
            return

        if self.controller.has_any_valid_move(self.controller.player_hand):
            self.show_error("You already have a playable tile in your hand!")
            return

        self.controller.handle_draw_or_pass()

    def on_new_game_clicked(self):
        """بدء جولة جديدة"""
        self.controller.reset_game()

    def show_error(self, message):
        """عرض رسالة تنبيه للاعب"""
        messagebox.showwarning("Invalid Action", message)
