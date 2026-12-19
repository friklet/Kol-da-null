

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