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

# Проверяем именно этот пароль
password = "Qwerty123!"
print("Баллов:", check_password(password))