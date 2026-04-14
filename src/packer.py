"""
MaxRects Bin Packing Algorithm
Implements the MaxRects algorithm for efficient 2D rectangle packing.
Supports multiple heuristics: BestShortSideFit, BestLongSideFit,
BestAreaFit, BottomLeftRule, ContactPointRule.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class PackHeuristic(Enum):
    BEST_SHORT_SIDE_FIT = "BestShortSideFit"
    BEST_LONG_SIDE_FIT = "BestLongSideFit"
    BEST_AREA_FIT = "BestAreaFit"
    BOTTOM_LEFT = "BottomLeft"
    CONTACT_POINT = "ContactPoint"


@dataclass
class Rect:
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0
    rotated: bool = False


@dataclass
class PackResult:
    placed: list = field(default_factory=list)  # list of (sprite_id, Rect)
    failed: list = field(default_factory=list)   # list of sprite_id
    width: int = 0
    height: int = 0
    occupancy: float = 0.0


class MaxRectsPacker:
    """MaxRects bin packing algorithm implementation."""

    def __init__(self, width: int, height: int, allow_rotation: bool = False, padding: int = 0):
        self.bin_width = width
        self.bin_height = height
        self.allow_rotation = allow_rotation
        self.padding = padding
        self.used_rects: list[Rect] = []
        self.free_rects: list[Rect] = [Rect(0, 0, width, height)]

    def insert(self, width: int, height: int, heuristic: PackHeuristic = PackHeuristic.BEST_SHORT_SIDE_FIT) -> Optional[Rect]:
        """Insert a single rectangle. Returns the placed Rect or None."""
        w = width + self.padding * 2
        h = height + self.padding * 2

        result = Rect()
        best_score1 = float('inf')
        best_score2 = float('inf')

        for free_rect in self.free_rects:
            # Try placing without rotation
            if free_rect.width >= w and free_rect.height >= h:
                score1, score2 = self._score(free_rect, w, h, heuristic)
                if score1 < best_score1 or (score1 == best_score1 and score2 < best_score2):
                    result.x = free_rect.x + self.padding
                    result.y = free_rect.y + self.padding
                    result.width = width
                    result.height = height
                    result.rotated = False
                    best_score1 = score1
                    best_score2 = score2

            # Try placing with rotation
            if self.allow_rotation and free_rect.width >= h and free_rect.height >= w:
                score1, score2 = self._score(free_rect, h, w, heuristic)
                if score1 < best_score1 or (score1 == best_score1 and score2 < best_score2):
                    result.x = free_rect.x + self.padding
                    result.y = free_rect.y + self.padding
                    result.width = height  # swapped due to rotation
                    result.height = width
                    result.rotated = True
                    best_score1 = score1
                    best_score2 = score2

        if best_score1 == float('inf'):
            return None

        # Place the rectangle (with padding)
        placed = Rect(result.x - self.padding, result.y - self.padding,
                       result.width + self.padding * 2, result.height + self.padding * 2)
        self._place_rect(placed)

        result_rect = Rect(result.x, result.y, result.width, result.height, result.rotated)
        self.used_rects.append(result_rect)
        return result_rect

    def _score(self, free_rect: Rect, width: int, height: int, heuristic: PackHeuristic):
        if heuristic == PackHeuristic.BEST_SHORT_SIDE_FIT:
            leftover_h = abs(free_rect.width - width)
            leftover_v = abs(free_rect.height - height)
            return min(leftover_h, leftover_v), max(leftover_h, leftover_v)
        elif heuristic == PackHeuristic.BEST_LONG_SIDE_FIT:
            leftover_h = abs(free_rect.width - width)
            leftover_v = abs(free_rect.height - height)
            return max(leftover_h, leftover_v), min(leftover_h, leftover_v)
        elif heuristic == PackHeuristic.BEST_AREA_FIT:
            area_fit = free_rect.width * free_rect.height - width * height
            leftover_h = abs(free_rect.width - width)
            leftover_v = abs(free_rect.height - height)
            return area_fit, min(leftover_h, leftover_v)
        elif heuristic == PackHeuristic.BOTTOM_LEFT:
            return free_rect.y + height, free_rect.x
        elif heuristic == PackHeuristic.CONTACT_POINT:
            score = self._contact_point_score(free_rect.x, free_rect.y, width, height)
            return -score, 0
        return 0, 0

    def _contact_point_score(self, x: int, y: int, width: int, height: int) -> int:
        score = 0
        if x == 0 or x + width == self.bin_width:
            score += height
        if y == 0 or y + height == self.bin_height:
            score += width
        for rect in self.used_rects:
            if rect.x == x + width or rect.x + rect.width == x:
                score += min(rect.y + rect.height, y + height) - max(rect.y, y)
            if rect.y == y + height or rect.y + rect.height == y:
                score += min(rect.x + rect.width, x + width) - max(rect.x, x)
        return score

    def _place_rect(self, node: Rect):
        new_free = []
        for free_rect in self.free_rects:
            split = self._split_free_node(free_rect, node)
            if split is not None:
                new_free.extend(split)
            else:
                new_free.append(free_rect)
        self.free_rects = self._prune(new_free)

    def _split_free_node(self, free_rect: Rect, used: Rect):
        # No overlap check
        if (used.x >= free_rect.x + free_rect.width or
            used.x + used.width <= free_rect.x or
            used.y >= free_rect.y + free_rect.height or
            used.y + used.height <= free_rect.y):
            return None

        result = []

        # Left
        if used.x > free_rect.x:
            result.append(Rect(free_rect.x, free_rect.y,
                               used.x - free_rect.x, free_rect.height))
        # Right
        if used.x + used.width < free_rect.x + free_rect.width:
            result.append(Rect(used.x + used.width, free_rect.y,
                               free_rect.x + free_rect.width - used.x - used.width,
                               free_rect.height))
        # Top
        if used.y > free_rect.y:
            result.append(Rect(free_rect.x, free_rect.y,
                               free_rect.width, used.y - free_rect.y))
        # Bottom
        if used.y + used.height < free_rect.y + free_rect.height:
            result.append(Rect(free_rect.x, used.y + used.height,
                               free_rect.width,
                               free_rect.y + free_rect.height - used.y - used.height))
        return result

    def _prune(self, rects: list[Rect]) -> list[Rect]:
        """Remove rects that are contained within others."""
        result = []
        for i, a in enumerate(rects):
            contained = False
            for j, b in enumerate(rects):
                if i == j:
                    continue
                if (b.x <= a.x and b.y <= a.y and
                    b.x + b.width >= a.x + a.width and
                    b.y + b.height >= a.y + a.height):
                    contained = True
                    break
            if not contained:
                result.append(a)
        return result

    def occupancy(self) -> float:
        total = sum(r.width * r.height for r in self.used_rects)
        return total / (self.bin_width * self.bin_height) if self.bin_width * self.bin_height > 0 else 0


def pack_sprites(sprites: dict, max_width: int = 4096, max_height: int = 4096,
                 padding: int = 1, allow_rotation: bool = False,
                 heuristic: PackHeuristic = PackHeuristic.BEST_SHORT_SIDE_FIT,
                 pot: bool = True, square: bool = False,
                 trim: bool = False) -> PackResult:
    """
    Pack a dict of {sprite_id: (width, height, trimmed_rect_or_none)} into a texture atlas.
    Returns PackResult with placed rects and statistics.
    """
    # Sort sprites by max side descending for better packing
    sorted_sprites = sorted(sprites.items(), key=lambda s: max(s[1][0], s[1][1]), reverse=True)

    packer = MaxRectsPacker(max_width, max_height, allow_rotation, padding)

    result = PackResult()
    for sprite_id, (w, h, *_) in sorted_sprites:
        rect = packer.insert(w, h, heuristic)
        if rect:
            result.placed.append((sprite_id, rect))
        else:
            result.failed.append(sprite_id)

    # Calculate actual used bounds
    if result.placed:
        max_x = max(r.x + r.width for _, r in result.placed)
        max_y = max(r.y + r.height for _, r in result.placed)

        if pot:
            max_x = _next_power_of_two(max_x)
            max_y = _next_power_of_two(max_y)

        if square:
            max_x = max_y = max(max_x, max_y)

        result.width = min(max_x, max_width)
        result.height = min(max_y, max_height)
    else:
        result.width = 0
        result.height = 0

    total_area = result.width * result.height
    used_area = sum(r.width * r.height for _, r in result.placed)
    result.occupancy = used_area / total_area if total_area > 0 else 0

    return result


def _next_power_of_two(n: int) -> int:
    """Return the next power of two >= n."""
    if n <= 0:
        return 1
    n -= 1
    n |= n >> 1
    n |= n >> 2
    n |= n >> 4
    n |= n >> 8
    n |= n >> 16
    return n + 1
