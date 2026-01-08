#include <random>
#include <string>
#include <cstring>

#define GUESS_OK              0     // Ввід коректний
#define ERR_LEN_NOT_4        -1     // Довжина введеного число не дорівню 4
#define ERR_LEADING_ZERO     -2     // Число починається з нуля 
#define ERR_DUPLICATE_DIGIT  -3     // Є повторювальні цифри
#define WIN 40                      // Вгадане число (4 bulls, 0 cows)

// Статична змінна, для зберігання значення секретного числа 
static std::string secret;

// Функція generateSecret генерує нове секретне число з 4 різник цифр,
// яке не починається з нуля
extern "C" __declspec(dllexport) void generateSecret() {
    secret.clear();             // Очищення старого значення secret для генерації нового
    std::random_device rd;      // Джерело випадковості для ініціалізації генератора
    std::mt19937 gen(rd());     // Генератор псевдовипадкових чисел (Mersenne Twister)
    
    // Набір усіх можливих цифр
    std::string digits = "0123456789";
    
    // Перемішуєм цифри, доки перша не буде нулем   
    while (true)
    {
        // Алгоритм Фішера–Єйтса для рівномірного перемішування
        char temp;
        for(int i = 9; i > 0; --i) {
            std::uniform_int_distribution<int> dist(0, i);
            int j = dist(gen);
            temp = digits[i];
            digits[i] = digits[j];
            digits[j] = temp;
        }

        // Перевірка, щоб секретне число не починалось з нуля
        if(digits[0] != '0') break;
    }

    // Формування секретного числа з перших чотирьох цифр
    for(int i = 0; i < 4; ++i) {
        secret += digits[i];
    }
}

// Функція validateGuess перевіряє, чи користувач ввів коректне число
int validateGuess(const char* guess) {

    // Перевірка, чи число складається саме з 4 цифр
    if(std::strlen(guess) != 4) return ERR_LEN_NOT_4;

    // Перевірка, чи число не починається з нуля
    if(guess[0] == '0') return ERR_LEADING_ZERO;
    
    // Перевірка, чи у числі усі цифри різні
    bool used[10] = {false};
    for(int i = 0; i < 4; ++i) {
        int d = guess[i] - '0';
        if(used[d]) return ERR_DUPLICATE_DIGIT;
         used[d] = true;
    }
    
    return GUESS_OK;
}

// Функція makeAttempt обробляє спробу гравця та визначає кількість 
// "биків" (bulls) і "корів" (cows)
extern "C" __declspec(dllexport) int makeAttempt(const char* guess) {

    // Перевірка коректності введеного числа
	int v = validateGuess(guess);
    if (v != 0){
        return v;   // Повертає код помилки
    }
    
    int bulls = 0, cows = 0;

    // Підрахунок биків та корів
	for (int i = 0; i < 4; ++i) {
		if (guess[i] == secret[i]) bulls++;
		else if (secret.find(guess[i]) != std::string::npos) cows++;
	}

    // Якщо всі 4 цифри вгадані, повертаємо число 40 (значення перемоги)
	if(bulls == 4) return WIN;

    // Повертаємо кількість биків та корів
	return bulls * 10 + cows;
}

// Функція showSecret повертаає значення секретного числа
extern "C" __declspec(dllexport) const char* showSecret() {
    return secret.c_str();
}