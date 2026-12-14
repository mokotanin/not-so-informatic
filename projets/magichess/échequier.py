"""
Jeu d'échecs classique en programmation orientée objet (Python + arcade, sans pygame).

Images modifiables (dossier assets/, créées automatiquement au 1er lancement) :
  - assets/board.png  : image du plateau (carrée, 8x8 cases, n'importe quelle taille)
  - assets/pieces.png : planche de pièces, 6 colonnes x 2 lignes
        colonnes : Roi, Dame, Tour, Fou, Cavalier, Pion
        ligne 1 = blancs, ligne 2 = noirs  (cases de taille égale)
Remplacez ces fichiers par les vôtres : aucun changement de code nécessaire.

Commandes : clic = sélectionner / jouer | U = annuler | R = recommencer | Échap = quitter
"""

import copy
import os

import arcade
from PIL import Image, ImageDraw, ImageFont

SQ = 80  # taille d'une case à l'écran (px)
BAR = 40  # hauteur de la barre de statut (en bas)
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
BOARD_FILE = os.path.join(ASSETS_DIR, "board.png")
PIECES_FILE = os.path.join(ASSETS_DIR, "pieces.png")
SHEET_ORDER = ["K", "Q", "R", "B", "N", "P"]  # ordre des colonnes de pieces.png


# ----------------------------------------------------------------- Pièces ---
class Move:
    def __init__(self, src, dst, kind=None):
        self.src, self.dst, self.kind = (
            src,
            dst,
            kind,
        )  # kind: None/'ep'/'castle'/'promo'


class Piece:
    symbol = "?"

    def __init__(self, color, pos):
        self.color, self.pos, self.moved = color, pos, False

    def pseudo_moves(self, board):
        raise NotImplementedError

    def attacks(self, board):
        return [m.dst for m in self.pseudo_moves(board)]

    def _slide(self, board, dirs):
        moves = []
        for dr, dc in dirs:
            r, c = self.pos[0] + dr, self.pos[1] + dc
            while Board.inside(r, c):
                t = board.at(r, c)
                if t is None:
                    moves.append(Move(self.pos, (r, c)))
                else:
                    if t.color != self.color:
                        moves.append(Move(self.pos, (r, c)))
                    break
                r, c = r + dr, c + dc
        return moves

    def _steps(self, board, deltas):
        moves = []
        for dr, dc in deltas:
            r, c = self.pos[0] + dr, self.pos[1] + dc
            if Board.inside(r, c):
                t = board.at(r, c)
                if t is None or t.color != self.color:
                    moves.append(Move(self.pos, (r, c)))
        return moves


ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


class Rook(Piece):
    symbol = "R"

    def pseudo_moves(self, board):
        return self._slide(board, ROOK_DIRS)


class Bishop(Piece):
    symbol = "B"

    def pseudo_moves(self, board):
        return self._slide(board, BISHOP_DIRS)


class Queen(Piece):
    symbol = "Q"

    def pseudo_moves(self, board):
        return self._slide(board, ROOK_DIRS + BISHOP_DIRS)


class Knight(Piece):
    symbol = "N"

    def pseudo_moves(self, board):
        return self._steps(
            board,
            [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)],
        )


class Pawn(Piece):
    symbol = "P"

    def _dir(self):
        return -1 if self.color == "w" else 1

    def attacks(self, board):
        r, c = self.pos
        return [
            (r + self._dir(), c + dc)
            for dc in (-1, 1)
            if Board.inside(r + self._dir(), c + dc)
        ]

    def pseudo_moves(self, board):
        r, c = self.pos
        d = self._dir()
        start = 6 if self.color == "w" else 1
        moves = []

        def add(dst, kind=None):
            if dst[0] in (0, 7):
                kind = "promo"
            moves.append(Move(self.pos, dst, kind))

        if Board.inside(r + d, c) and board.at(r + d, c) is None:
            add((r + d, c))
            if r == start and board.at(r + 2 * d, c) is None:
                add((r + 2 * d, c))
        for tr, tc in ((r + d, c - 1), (r + d, c + 1)):
            if not Board.inside(tr, tc):
                continue
            t = board.at(tr, tc)
            if t is not None and t.color != self.color:
                add((tr, tc))
            elif t is None and board.ep == (tr, tc):
                add((tr, tc), "ep")
        return moves


class King(Piece):
    symbol = "K"

    def attacks(self, board):
        r, c = self.pos
        return [
            (r + dr, c + dc)
            for dr in (-1, 0, 1)
            for dc in (-1, 0, 1)
            if (dr or dc) and Board.inside(r + dr, c + dc)
        ]

    def pseudo_moves(self, board):
        moves = self._steps(
            board, [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
        )
        r, c = self.pos
        enemy = "b" if self.color == "w" else "w"
        if not self.moved and not board.is_attacked(self.pos, enemy):
            # (colonne de la tour, cases à vider, cases traversées par le roi, destination)
            for rc, empty, passing, dest in (
                (7, (5, 6), (5, 6), 6),
                (0, (1, 2, 3), (3, 2), 2),
            ):
                rook = board.at(r, rc)
                if (
                    isinstance(rook, Rook)
                    and not rook.moved
                    and rook.color == self.color
                    and all(board.at(r, x) is None for x in empty)
                    and not any(board.is_attacked((r, x), enemy) for x in passing)
                ):
                    moves.append(Move(self.pos, (r, dest), "castle"))
        return moves


PIECE_CLASSES = {"K": King, "Q": Queen, "R": Rook, "B": Bishop, "N": Knight, "P": Pawn}


# ---------------------------------------------------------------- Plateau ---
class Board:
    def __init__(self):
        self.grid = [[None] * 8 for _ in range(8)]
        self.turn = "w"
        self.ep = None  # case de prise en passant possible
        self.setup()

    @staticmethod
    def inside(r, c):
        return 0 <= r < 8 and 0 <= c < 8

    def at(self, r, c):
        return self.grid[r][c]

    def put(self, piece):
        self.grid[piece.pos[0]][piece.pos[1]] = piece

    def setup(self):
        back = "RNBQKBNR"
        for c, s in enumerate(back):
            self.put(PIECE_CLASSES[s]("b", (0, c)))
            self.put(PIECE_CLASSES[s]("w", (7, c)))
            self.put(Pawn("b", (1, c)))
            self.put(Pawn("w", (6, c)))

    def copy(self):
        b = Board.__new__(Board)
        b.grid = [[None] * 8 for _ in range(8)]
        b.turn, b.ep = self.turn, self.ep
        for p in self.pieces():
            b.put(copy.copy(p))
        return b

    def pieces(self, color=None):
        return [
            p
            for row in self.grid
            for p in row
            if p is not None and (color is None or p.color == color)
        ]

    def king_pos(self, color):
        for p in self.pieces(color):
            if isinstance(p, King):
                return p.pos

    def is_attacked(self, sq, by_color):
        return any(sq in p.attacks(self) for p in self.pieces(by_color))

    def in_check(self, color):
        return self.is_attacked(self.king_pos(color), "b" if color == "w" else "w")

    def apply(self, move):
        (r0, c0), (r1, c1) = move.src, move.dst
        p = self.at(r0, c0)
        if move.kind == "ep":
            self.grid[r0][c1] = None
        if move.kind == "castle":
            rf, rt = (7, 5) if c1 > c0 else (0, 3)
            rook = self.at(r0, rf)
            self.grid[r0][rf] = None
            rook.pos, rook.moved = (r0, rt), True
            self.grid[r0][rt] = rook
        self.grid[r0][c0] = None
        p.pos, p.moved = (r1, c1), True
        self.grid[r1][c1] = p
        self.ep = (
            ((r0 + r1) // 2, c0) if isinstance(p, Pawn) and abs(r1 - r0) == 2 else None
        )
        if move.kind == "promo":
            q = Queen(p.color, (r1, c1))
            q.moved = True
            self.grid[r1][c1] = q
        self.turn = "b" if self.turn == "w" else "w"

    def legal_moves(self, piece):
        legal = []
        for m in piece.pseudo_moves(self):
            test = self.copy()
            test.apply(m)
            if not test.in_check(piece.color):
                legal.append(m)
        return legal

    def all_legal(self, color):
        return [m for p in self.pieces(color) for m in self.legal_moves(p)]

    def status(self):
        """'' | 'check' | 'checkmate' | 'stalemate' pour le camp au trait."""
        has_moves = bool(self.all_legal(self.turn))
        check = self.in_check(self.turn)
        if not has_moves:
            return "checkmate" if check else "stalemate"
        return "check" if check else ""


# ----------------------------------------------------------------- Images ---
def _find_font(size):
    """Police avec les symboles d'échecs, ou None."""
    for name in (
        "DejaVuSans.ttf",
        "seguisym.ttf",
        "Symbola.ttf",
        "Arial Unicode.ttf",
        "/System/Library/Fonts/Apple Symbols.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return None


def create_default_board(path, cell=100):
    img = Image.new("RGB", (cell * 8, cell * 8))
    d = ImageDraw.Draw(img)
    for r in range(8):
        for c in range(8):
            col = (240, 217, 181) if (r + c) % 2 == 0 else (181, 136, 99)
            d.rectangle(
                [c * cell, r * cell, (c + 1) * cell - 1, (r + 1) * cell - 1], fill=col
            )
    img.save(path)


def create_default_pieces(path, cell=128):
    glyphs = {"K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟"}
    sheet = Image.new("RGBA", (cell * 6, cell * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(sheet)
    gfont = _find_font(int(cell * 0.85))
    if gfont is None:
        try:
            lfont = ImageFont.load_default(int(cell * 0.5))
        except TypeError:
            lfont = ImageFont.load_default()
    for row, color in enumerate(("w", "b")):
        fill, edge = (
            ((250, 250, 250), (20, 20, 20))
            if color == "w"
            else ((40, 40, 40), (230, 230, 230))
        )
        for i, s in enumerate(SHEET_ORDER):
            cx, cy = i * cell + cell // 2, row * cell + cell // 2
            if gfont:
                d.text(
                    (cx, cy),
                    glyphs[s],
                    font=gfont,
                    fill=fill,
                    anchor="mm",
                    stroke_width=3,
                    stroke_fill=edge,
                )
            else:  # pas de police avec symboles : lettre dans un disque
                r = int(cell * 0.42)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=edge)
                r = int(cell * 0.37)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
                d.text((cx, cy), s, font=lfont, fill=edge, anchor="mm")
    sheet.save(path)


class Assets:
    """Charge les images du plateau et des pièces (modifiables dans assets/)."""

    def __init__(self):
        os.makedirs(ASSETS_DIR, exist_ok=True)
        if not os.path.exists(BOARD_FILE):
            create_default_board(BOARD_FILE)
        if not os.path.exists(PIECES_FILE):
            create_default_pieces(PIECES_FILE)
        self.board = arcade.Texture(Image.open(BOARD_FILE).convert("RGBA"))
        sheet = Image.open(PIECES_FILE).convert("RGBA")
        cw, ch = sheet.width // 6, sheet.height // 2
        self.pieces = {}
        for row, color in enumerate(("w", "b")):
            for i, s in enumerate(SHEET_ORDER):
                cell = sheet.crop((i * cw, row * ch, (i + 1) * cw, (row + 1) * ch))
                self.pieces[(color, s)] = arcade.Texture(cell)


# ------------------------------------------------------------------- Jeu ---
class Game(arcade.Window):
    def __init__(self):
        super().__init__(SQ * 8, SQ * 8 + BAR, "Échecs")
        self.assets = Assets()
        self.status_label = arcade.Text(
            "", 10, BAR // 2, arcade.color.WHITE_SMOKE, 15, anchor_y="center"
        )
        self.reset()

    def reset(self):
        self.board = Board()
        self.history = []  # pile d'états pour « annuler »
        self.selected = None
        self.targets = {}  # case -> Move
        self.last = None
        self.state = ""
        self.promoting = None  # case du pion à promouvoir

    # --- conversions case <-> pixels (origine arcade en bas à gauche) ---
    @staticmethod
    def square_xy(r, c):
        return c * SQ, BAR + (7 - r) * SQ

    # --- logique ---
    def on_mouse_press(self, x, y, button, modifiers):
        if (
            button != arcade.MOUSE_BUTTON_LEFT
            or y < BAR
            or self.promoting
            or self.state in ("checkmate", "stalemate")
        ):
            return
        r, c = 7 - int((y - BAR) // SQ), int(x // SQ)
        if not Board.inside(r, c):
            return
        if (r, c) in self.targets:
            self.play(self.targets[(r, c)])
            return
        p = self.board.at(r, c)
        if p and p.color == self.board.turn:
            self.selected = (r, c)
            self.targets = {m.dst: m for m in self.board.legal_moves(p)}
        else:
            self.selected, self.targets = None, {}

    def play(self, move):
        self.history.append((self.board.copy(), self.last, self.state))
        self.board.apply(move)
        self.last = (move.src, move.dst)
        self.selected, self.targets = None, {}
        if move.kind == "promo":
            self.promoting = move.dst
        else:
            self.state = self.board.status()

    def promote(self, symbol):
        r, c = self.promoting
        old = self.board.at(r, c)
        new = PIECE_CLASSES[symbol](old.color, (r, c))
        new.moved = True
        self.board.grid[r][c] = new
        self.promoting = None
        self.state = self.board.status()

    def undo(self):
        if self.history:
            self.board, self.last, self.state = self.history.pop()
            self.selected, self.targets, self.promoting = None, {}, None

    def on_key_press(self, key, modifiers):
        K = arcade.key
        if key == K.ESCAPE:
            arcade.exit()
        elif self.promoting:
            s = {K.Q: "Q", K.R: "R", K.B: "B", K.N: "N"}.get(key)
            if s:
                self.promote(s)
        elif key == K.R:
            self.reset()
        elif key == K.U:
            self.undo()

    # --- affichage ---
    def status_text(self):
        who = "Blancs" if self.board.turn == "w" else "Noirs"
        if self.promoting:
            return "Promotion : Q (dame) / R (tour) / B (fou) / N (cavalier)"
        if self.state == "checkmate":
            winner = "Noirs" if self.board.turn == "w" else "Blancs"
            return f"Échec et mat ! Les {winner} gagnent  (R = rejouer)"
        if self.state == "stalemate":
            return "Pat : partie nulle  (R = rejouer)"
        return f"Trait aux {who}" + ("  — ÉCHEC !" if self.state == "check" else "")

    def _highlight(self, r, c, color):
        x, y = self.square_xy(r, c)
        arcade.draw_rect_filled(arcade.LBWH(x, y, SQ, SQ), color)

    def on_draw(self):
        self.clear(arcade.color.BLACK)
        arcade.draw_texture_rect(self.assets.board, arcade.LBWH(0, BAR, SQ * 8, SQ * 8))
        if self.last:
            for r, c in self.last:
                self._highlight(r, c, (255, 255, 0, 70))
        if self.state in ("check", "checkmate"):
            self._highlight(*self.board.king_pos(self.board.turn), (255, 0, 0, 110))
        if self.selected:
            self._highlight(*self.selected, (60, 200, 60, 110))
        for p in self.board.pieces():
            x, y = self.square_xy(*p.pos)
            arcade.draw_texture_rect(
                self.assets.pieces[(p.color, p.symbol)], arcade.LBWH(x, y, SQ, SQ)
            )
        for r, c in self.targets:
            x, y = self.square_xy(r, c)
            arcade.draw_circle_filled(x + SQ / 2, y + SQ / 2, SQ / 8, (40, 40, 40, 140))
        arcade.draw_rect_filled(arcade.LBWH(0, 0, SQ * 8, BAR), (35, 35, 35))
        self.status_label.text = self.status_text()
        self.status_label.draw()


if __name__ == "__main__":
    Game()
    arcade.run()
