

def check_password(password):
    score = 0

    if len(password) >= 8:
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(not c.isalnum() for c in password):
        score += 1

    return score
    
password = "Qwerty123!"
print(check_password(password))

#----------------------------------------

def checksum(text):
    total = 0
    for char in text:
        total += ord(char)
    return total % 1000

# плавелка 
print(checksum("abc"))

#----------------------------------------

def find_phishing(text, aaaaaaapastnost):
    text_lower = text.lower()
    count = 0
    for word in aaaaaaapastnost:
        count += text_lower.count(word.lower())
    return count



text = "Ваш аккаунт взломан, срочно обновите пароль"
aaaaaaapastnost = ["взломан", "пароль", "срочно"]

print(find_phishing(text, aaaaaaapastnost))

#----------------------------------------

def mse(real, predicted):
    total = 0
    for i in range(len(real)):
        diff = real[i] - predicted[i]
        total += diff * diff
    return total / len(real)


real = [1.0, 2.0, 3.0]
predicted = [1.5, 2.5, 2.0]

print(mse(real, predicted))
# это проверка^^^^^ хочу домой
#----------------------------------------

def dotproduct(features, weights):
    total = 0
    for i in range(len(features)):
        total += features[i] * weights[i]
    return total

# проверка и домой
features = [2, 3, -1]
weights = [4, -2, 5]

print(dotproduct(features, weights))
