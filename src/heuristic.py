def evaluate_pips(tile):
    return float(tile.pips())


def evaluate_doubles(tile):
    return 4.0 if tile.is_double() else 0.0


def evaluate_mobility(tile, hand):
    remaining = set()
    removed_one = False
    for t in hand:
        if not removed_one and t == tile:
            removed_one = True
            continue
        remaining.add(t.left)
        remaining.add(t.right)
    return float(len(remaining)) * 1.5


def evaluate_blocking(tile, side, board, boneyard_count=0):
    ends = board.get_ends()
    if ends == (None, None):
        return 1.0 if tile.left != tile.right else 0.0

    left_end, right_end = ends
    if side == "left":
        new_left = tile.left if tile.right == left_end else tile.right
        new_right = right_end
    else:
        new_left = left_end
        new_right = tile.right if tile.left == right_end else tile.left

    score = 1.5 if new_left == new_right else 0.0
    if boneyard_count <= 4:
        score += 1.0
    return score


def score_move(tile, side, hand, board, boneyard_count=0):
    return (
        evaluate_pips(tile)
        + evaluate_doubles(tile)
        + evaluate_mobility(tile, hand)
        + evaluate_blocking(tile, side, board, boneyard_count)
    )