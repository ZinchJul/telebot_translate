import json
import telebot
from telebot.types import Message
from telebot import custom_filters
from telebot.storage import StateMemoryStorage

from site_API.core import site_api, url
from settings import SiteSettings
from database.common.models import db, History
from database.core import crud

from tg_API.util.states import States

site = SiteSettings()

get_langs = site_api.get_getLangs()
lookups = site_api.get_lookup()
print_result = site_api.print_tr()

state_storage = StateMemoryStorage()
bot = telebot.TeleBot(site.bot_token.get_secret_value(), state_storage=state_storage)

available_langs = get_langs('GET', url, timeout=3)
available_langs = available_langs.json()

db_write = crud.create()
db_read = crud.retrieve()
db_select = crud.select()


@bot.message_handler(commands=['start'])
def start(message: Message) -> None:
    bot.send_message(
        message.chat.id,
        'Привет! Я бот Яндекс.Словаря. Я умею переводить слова и подбирать синонимы.\n\n'
        '- /set_lang. Выбрать направление перевода\n'
        '- /lookup. Перевести слово\n'
        '- /history. Показать последние 10 запросов'
    )
    bot.set_state(message.from_user.id, States.base, message.chat.id)


@bot.message_handler(commands=['set_lang'])
def set_lang_command(message: Message) -> None:
    try:
        lang_list = ', '.join(available_langs)
        bot.send_message(message.chat.id, f'Выберите один из представленных направлений перевода:\n\n{lang_list}')
        bot.set_state(message.from_user.id, States.lang, message.chat.id)
    except ConnectionError:
        bot.send_message(message.chat.id, 'Ошибка соединения с сервером Яндекс.Словаря')

@bot.message_handler(state=States.lang)
def set_lang(message: Message) -> None:
    chosen_lang = message.text
    if chosen_lang not in available_langs:
        bot.send_message(message.chat.id, 'Такого направления перевода нет. Попробуйте еще раз')
        return

    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['lang'] = message.text
        bot.send_message(message.chat.id, f'Выбрано направление {data["lang"]}')

    bot.send_message(message.chat.id, "Для поиска напишите /lookup")
    bot.set_state(message.from_user.id, States.base, message.chat.id)


@bot.message_handler(commands=['lookup'])
def lookup_command(message: Message) -> None:
    bot.send_message(
        message.chat.id,
        'Введите слово для поиска.\n'
        'Для смены направления напишите /set_lang'
    )
    bot.set_state(message.from_user.id, States.lookup, message.chat.id)


@bot.message_handler(state=States.lookup)
def lookup(message: Message) -> None:
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        try:
            result = lookups("GET", url, langs=data.get('lang'), text=message.text, timeout=3)
            result = result.json()
            result_to_print = print_result(result, message.text)
            translate_list = '\n'.join(result_to_print)
            data_db = [{"langs": data.get('lang'), "word": message.text, "translation": translate_list}]
            db_write(db, History, data_db)
            bot.send_message(message.chat.id, f'По данным Яндекс.Словаря:\n{translate_list}')
        except ConnectionError:
            bot.send_message(message.chat.id, 'Ошибка соединения с сервером Яндекс.Словаря')
        except AttributeError:
            bot.send_message(message.chat.id, 'Ошибка. Попробуйте еще раз.')
    bot.send_message(message.chat.id, 'Введите слово для поиска\n'
                                      'Для смены направления напишите /set_lang\n'
                                      'Для вывода последних 10 запросов напишите /start, затем /history')


@bot.message_handler(commands=['history'])
def history_command(message: Message) -> None:
    bot.send_message(
        message.chat.id,
        'Последние 10 запросов:\n'
    )
    list_result = []
    result = db_select(db, History)
    for i_elem in result:
        list_result.append(f'\nЯзыковая пара: {i_elem.langs}')
        list_result.append(f'слово: {i_elem.word}')
        list_result.append(f'перевод: {i_elem.translation};\n')
    if len(list_result) == 0:
        bot.send_message(message.chat.id, 'Количество запросов равно 0.')
        return
    result_to_str = ', '.join(list_result)
    bot.send_message(message.chat.id, f'{result_to_str}')
    bot.send_message(message.chat.id, 'Для смены направления напишите /set_lang\n'
                                      'Для поиска напишите /lookup')
    bot.set_state(message.from_user.id, States.history, message.chat.id)


if __name__ == '__main__':
    bot.add_custom_filter(custom_filters.StateFilter(bot))
    bot.set_my_commands([
        telebot.types.BotCommand("set_lang", "Сменить направление перевода"),
        telebot.types.BotCommand("lookup", "Поиск слова"),
        telebot.types.BotCommand("history", "Последние 10 запросов")
    ])
    bot.polling(none_stop=True, interval=0)
