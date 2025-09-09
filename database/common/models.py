from datetime import datetime
import peewee as pw


db = pw.SqliteDatabase('history.db')


class ModelBase(pw.Model):
    created_at = pw.DateField(default=datetime.now())

    class Meta:
        database = db


class History(ModelBase):
    langs = pw.TextField()
    word = pw.TextField()
    translation = pw.TextField()

    def __str__(self):
        return f'\nЯзыковая пара {self.langs}, слово: "{self.word}", перевод: {self.translation}\n'
