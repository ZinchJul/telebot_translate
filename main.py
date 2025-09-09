import tg_API.core

tg_API.core.bot.add_custom_filter(tg_API.core.custom_filters.StateFilter(tg_API.core.bot))
tg_API.core.bot.set_my_commands([
    tg_API.core.telebot.types.BotCommand("set_lang", "Сменить направление перевода"),
    tg_API.core.telebot.types.BotCommand("lookup", "Поиск слова"),
    tg_API.core.telebot.types.BotCommand("history", "Последние 10 запросов")
])

tg_API.core.bot.polling(none_stop=True, interval=0)


