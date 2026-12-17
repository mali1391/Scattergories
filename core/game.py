"""Core game logic for Esm-Famil.

All core functionality is intentionally kept in this single file:
- room-code and letter generation
- player data
- round setup
- answer validation
- accepted-answer storage

The original game source validates answers by checking that the first
character matches the selected round letter. This module preserves that rule.
"""

from dataclasses import dataclass, field
import random
import string
from typing import Dict, Iterable, List, Optional


DEFAULT_CATEGORIES = [
    "نام",
    "نام خانوادگی",
    "شهر",
    "کشور",
    "غذا",
    "حیوان",
    "اشیا",
]

PERSIAN_LETTERS = "ابپتجچحخدذرزژسشصضطظعغفقکگلمنوهی"


def make_room_code(length: int = 6) -> str:
    """Create a readable invitation code."""
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(random.choice(alphabet) for _ in range(length))


def random_letter() -> str:
    """Choose a random Persian letter for a round."""
    return random.choice(PERSIAN_LETTERS)


def valid_answer(answer: Optional[str], letter: str) -> bool:
    """Return True when an answer starts with the selected letter."""
    answer = (answer or "").strip()
    letter = (letter or "").strip()
    return bool(answer and letter) and answer[0].casefold() == letter[0].casefold()


@dataclass
class Player:
    """Information and score for one player."""

    player_id: str
    name: str
    score: int = 0
    is_host: bool = False


@dataclass
class GameRound:
    """Answers submitted by players during one round."""

    letter: str
    categories: List[str]
    answers: Dict[str, Dict[str, str]] = field(default_factory=dict)
    finished_players: List[str] = field(default_factory=list)


class EsmFamilGame:
    """Game rules and state, independent from the GUI and networking layer."""

    def __init__(self, categories: Optional[Iterable[str]] = None):
        """Initialize the game with cleaned categories and empty player and round state."""
        self.categories = self._clean_categories(
            categories if categories is not None else DEFAULT_CATEGORIES
        )
        self.players: Dict[str, Player] = {}
        self.current_round: Optional[GameRound] = None

    @staticmethod
    def _clean_categories(categories: Iterable[str]) -> List[str]:
        """Convert category values to clean strings and remove blanks and duplicates."""
        cleaned = []
        for category in categories:
            value = str(category).strip()
            if value and value not in cleaned:
                cleaned.append(value)
        return cleaned

    def set_categories(self, categories: Iterable[str]) -> None:
        """Set the categories used in upcoming rounds."""
        cleaned = self._clean_categories(categories)
        if not cleaned:
            raise ValueError("At least one category is required.")
        self.categories = cleaned

    def add_player(
        self, player_id: str, name: str, is_host: bool = False
    ) -> Player:
        """Add or update a player."""
        clean_name = str(name).strip()
        if not player_id or not clean_name:
            raise ValueError("Player ID and name are required.")

        player = Player(
            player_id=str(player_id),
            name=clean_name,
            is_host=bool(is_host),
        )
        self.players[player.player_id] = player
        return player

    def remove_player(self, player_id: str) -> None:
        """Remove a player from the game."""
        self.players.pop(player_id, None)
        if self.current_round:
            self.current_round.answers.pop(player_id, None)
            if player_id in self.current_round.finished_players:
                self.current_round.finished_players.remove(player_id)

    def start_round(self, letter: Optional[str] = None) -> GameRound:
        """Start a new round with the selected or a random letter."""
        selected_letter = (letter or random_letter()).strip()
        if len(selected_letter) != 1:
            raise ValueError("The round letter must contain exactly one character.")

        self.current_round = GameRound(
            letter=selected_letter,
            categories=self.categories.copy(),
        )
        return self.current_round

    def validate_answers(self, answers: Dict[str, str]) -> Dict[str, str]:
        """Validate all category answers using the original first-letter rule.

        Empty or invalid answers are rejected. The returned dictionary contains
        only valid answers; invalid categories are omitted.
        """
        if self.current_round is None:
            raise RuntimeError("Start a round before submitting answers.")

        accepted = {}
        for category in self.current_round.categories:
            answer = str(answers.get(category, "") or "").strip()
            if valid_answer(answer, self.current_round.letter):
                accepted[category] = answer
        return accepted

    def submit_answers(
        self, player_id: str, answers: Dict[str, str]
    ) -> Dict[str, str]:
        """Save a player's valid answers and mark invalid ones as rejected."""
        if self.current_round is None:
            raise RuntimeError("Start a round before submitting answers.")
        if player_id not in self.players:
            raise KeyError(f"Unknown player: {player_id}")

        accepted = self.validate_answers(answers)
        self.current_round.answers[player_id] = accepted
        if player_id not in self.current_round.finished_players:
            self.current_round.finished_players.append(player_id)
        return accepted

    def get_round_results(self) -> Dict[str, Dict[str, str]]:
        """Return a copy of the current round's accepted answers."""
        if self.current_round is None:
            return {}
        return {
            player_id: player_answers.copy()
            for player_id, player_answers in self.current_round.answers.items()
        }

    def change_score(self, player_id: str, new_score: int) -> None:
        """Set a player's score; useful for host score management."""
        if player_id not in self.players:
            raise KeyError(f"Unknown player: {player_id}")
        self.players[player_id].score = int(new_score)

    def add_score(self, player_id: str, points: int) -> None:
        """Add points when the game's scoring rule has been selected."""
        if player_id not in self.players:
            raise KeyError(f"Unknown player: {player_id}")
        self.players[player_id].score += int(points)

    def get_scores(self) -> Dict[str, int]:
        """Return the current scores."""
        return {
            player_id: player.score
            for player_id, player in self.players.items()
        }
