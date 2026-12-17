import random
import string

DEFAULT_CATEGORIES = ["نام", "نام خانوادگی", "شهر", "کشور", "غذا", "حیوان", "اشیا"]

def make_room_code(length=6):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(random.choice(alphabet) for _ in range(length))

def random_letter():
    return random.choice(list("ابپتجچحخدذرزژسشصضطظعغفقکگلمنوهی"))

def valid_answer(answer, letter):
    answer = (answer or "").strip()
    return bool(answer) and answer[0].lower() == letter.lower()
