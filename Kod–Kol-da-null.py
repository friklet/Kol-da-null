import pandas as pd

df = pd.read_csv('ваш_файл.csv')
print(round(df['Колонка_Счастье'].corr(df['Колонка_Температура']), 2))