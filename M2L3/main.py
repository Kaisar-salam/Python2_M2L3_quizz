
import telebot
from config import token
# Задание 7 - испортируй команду defaultdict
from collections import defaultdict
from logic import quiz_questions
import os

user_responses = {} 
# Задание 8 - создай словарь points для сохранения количества очков пользователя
points=defaultdict(int)

bot = telebot.TeleBot(token)

def send_question(chat_id):
    if user_responses[chat_id] > 0:
        try:
            bot.delete_message(chat_id, user_responses[chat_id] - 1)
        except:
    
            pass
    
    current_question = quiz_questions[user_responses[chat_id]] 
    if hasattr( current_question , 'image_url') and current_question.image_url:
        # Проверяем существует ли файл
        if os.path.exists(current_question.image_url):
            with open(current_question.image_url, 'rb') as photo:
                bot.send_photo(chat_id, photo)
        else:
            print(f"Файл не найден: {current_question.image_url}")

    bot.send_message(chat_id, quiz_questions[user_responses[chat_id]].text, reply_markup=quiz_questions[user_responses[chat_id]].gen_markup())

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except:
        pass

    if call.data == "correct":
        bot.answer_callback_query(call.id, "Answer is correct")
        # Задание 9 - добавь очки пользователю за правильный ответ
        points[call.message.chat.id]+=1
    elif call.data == "wrong":
        bot.answer_callback_query(call.id,  "Answer is wrong")
        
    # Задание 5 - реализуй счетчик вопросов
    user_responses[call.message.chat.id]+=1

    # Задание 6 - отправь пользователю сообщение с количеством его набранных очков, если он ответил на все вопросы, а иначе отправь следующий вопрос
    if user_responses[call.message.chat.id]>=len(quiz_questions):
        bot.send_message(call.message.chat.id, "The end")
        score = points[call.message.chat.id]
        bot.send_message(call.message.chat.id,  f"\nYou scored: {score} points from {len(quiz_questions)} ")


    else:
        send_question(call.message.chat.id)

@bot.message_handler(commands=['start'])
def start(message):
    user_responses[message.chat.id] = 0
    points[message.chat.id] = 0
    send_question(message.chat.id)


bot.infinity_polling()
