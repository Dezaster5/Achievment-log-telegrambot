import os
import sys
from dotenv import load_dotenv

load_dotenv()

import telebot
from telebot import types
import openpyxl

TOKEN = os.getenv('BOT_TOKEN')
if not TOKEN:
    print('ERROR: BOT_TOKEN not found in environment. Create a .env file or set the BOT_TOKEN environment variable.')
    sys.exit(1)

bot = telebot.TeleBot(TOKEN)

student_grades = {}
student_groups = {}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Я бот для отслеживания успеваемости студентов.")

@bot.message_handler(commands=['grade'])
def update_grade(message):
    content = message.text.split()
    if len(content) != 5:
        bot.reply_to(message, "Пожалуйста, используйте формат: /grade имя_студента группа предмет оценка")
    else:
        student, group, subject, grade = content[1], content[2], content[3], content[4]
        if student not in student_grades:
            student_grades[student] = {}
            student_groups[student] = group
        student_grades[student][subject] = grade
        bot.reply_to(message, f"Оценка {grade} по предмету {subject} для студента {student} из группы {group} успешно сохранена!")

@bot.message_handler(commands=['report'])
def send_report(message):
    content = message.text.split()
    if len(content) != 2:
        bot.reply_to(message, "Пожалуйста, используйте формат: /report [группа]")
    else:
        group = content[1]
        if group.lower() == 'all':
            # Display list of groups to choose from
            markup = types.ReplyKeyboardMarkup(row_width=1, one_time_keyboard=True)
            for grp in set(student_groups.values()):
                markup.add(types.KeyboardButton(grp))
            bot.reply_to(message, "Выберите группу:", reply_markup=markup)
        else:
            report = ""
            for student, grades in student_grades.items():
                if student_groups[student] == group:
                    report += f"\nСтудент {student}:\n"
                    report += "\n".join([f"{subject}: {grade}" for subject, grade in grades.items()])
            if report == "":
                bot.reply_to(message, f"В группе {group} пока нет оценок.")
            else:
                bot.reply_to(message, f"Отчет об успеваемости группы {group}:\n{report}")

@bot.message_handler(commands=['export'])
def export_data(message):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(['Студент', 'Группа', 'Предмет', 'Оценка'])
    for student, grades in student_grades.items():
        for subject, grade in grades.items():
            ws.append([student, student_groups[student], subject, grade])
    wb.save('student_grades.xlsx')
    bot.send_document(message.chat.id, open('student_grades.xlsx', 'rb'))

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    if message.text in set(student_groups.values()):
        send_report(message)
    else:
        bot.reply_to(message, "Пожалуйста, используйте команды: /start, /grade, /report, /export")

bot.polling()
