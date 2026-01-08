import unittest
from gui.dllBridge import makeAttempt, generateNewSecret, getSecret


class TestBullsAndCowsLogic(unittest.TestCase):
    """
    Unit-тести логіки гри Bulls and Cows (C++ DLL)
    """

    def setUp(self):
        """Виконується перед кожним тестом"""
        generateNewSecret()
        self.secret = getSecret()

    # Тести генерації секретного числа
    def test_secret_length_is_4(self):
        """Секретне число має довжину 4"""
        self.assertEqual(len(self.secret), 4)

    def test_secret_contains_only_digits(self):
        """Секретне число складається лише з цифр"""
        self.assertTrue(self.secret.isdigit())

    def test_secret_has_no_duplicates(self):
        """У секретному числі немає повторюваних цифр"""
        self.assertEqual(len(set(self.secret)), 4)

    def test_secret_not_start_with_zero(self):
        """Секретне число не починається з нуля"""
        self.assertNotEqual(self.secret[0], '0')

    # Тести валідації вводу
    def test_invalid_length_less_than_4(self):
        """Некоректна довжина (менше 4 цифр)"""
        self.assertEqual(makeAttempt("123"), -1)

    def test_leading_zero(self):
        """Число починається з нуля"""
        self.assertEqual(makeAttempt("0123"), -2)

    def test_duplicate_digits(self):
        """Число містить повторювані цифри"""
        self.assertEqual(makeAttempt("1123"), -3)

    # Тести ігрової логіки
    def test_win_condition(self):
        """Введення секретного числа повертає WIN (40)"""
        self.assertEqual(makeAttempt(self.secret), 40)

    def test_zero_bulls_possible(self):
        """Можлива ситуація з 0 bulls"""
        guess = "9876"
        if guess != self.secret:
            res = makeAttempt(guess)
            self.assertTrue(res >= 0)

    def test_bulls_cows_format(self):
        """
        Перевірка формату результату:
        bulls * 10 + cows
        """
        guess = self.secret[::-1]  # перевернуте число
        res = makeAttempt(guess)
        self.assertTrue(0 <= res <= 40)

    def test_multiple_attempts_consistent(self):
        """Секрет не змінюється між спробами"""
        r1 = makeAttempt("1234")
        r2 = makeAttempt("1234")
        self.assertEqual(r1, r2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
