from settings import SiteSettings
import requests

site = SiteSettings()


def _make_response(method: str, url: str, timeout: int, success=200):
    response = requests.request(
        method,
        url,
        timeout=timeout
    )
    status_code = response.status_code

    if status_code == success:
        return response

    return status_code


def _getLangs(method: str, url: str, timeout: int, func=_make_response):
    need_url = "{0}/getLangs?key={1}".format(url, site.api_key.get_secret_value())
    response = func(
            method,
            need_url,
            timeout=timeout
        )

    return response


def _lookup(method: str, url: str, langs: str, text: str, timeout: int, func=_make_response):
    need_url = "{0}/lookup?key={1}&lang={2}&text={3}".format(url, site.api_key.get_secret_value(), langs, text)

    response = func(
        method,
        need_url,
        timeout=timeout
    )

    return response


def genetate_all_items(struct):
    if isinstance(struct, dict):
        for key, val in struct.items():
            yield key, val
            yield from genetate_all_items(val)
    elif isinstance(struct, list):
        for elem in struct:
            yield from genetate_all_items(elem)


def get_translate(elem, get_list):

    for a, b in genetate_all_items(elem):
        if a == 'tr':
            for i_elem in b:
                get_list.append(f'Перевод: {i_elem["text"]}')
                try:
                    for j_elem, z_elem in genetate_all_items(i_elem['syn']):
                        if j_elem == 'text':
                            get_list.append(f'\tСиноним: {z_elem}')

                except LookupError:
                    get_list.append('\tСинонима в словаре нет')


def _print_translate(data: dict, text: str):
    tr_list = []
    for key, val in genetate_all_items(data):
        if key == "def":
            for elem in val:
                if elem['text'] == text and elem['pos'] == 'noun':
                    tr_list.append(f'Слово {text}, как часть речи: существительное')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'verb':
                    tr_list.append(f'Слово {text}, как часть речи: глагол')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'interjection':
                    tr_list.append(f'Слово {text}, как часть речи: междометие')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'adverb':
                    tr_list.append(f'Слово {text}, как часть речи: наречие')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'adjective':
                    tr_list.append(f'Слово {text}, как часть речи: прилагательное')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'numeral':
                    tr_list.append(f'Слово {text}, как часть речи: числительное')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'conjunction':
                    tr_list.append(f'Слово {text}, как часть речи: союз')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'particle':
                    tr_list.append(f'Слово {text}, как часть речи: частица')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'pronoun':
                    tr_list.append(f'Слово {text}, как часть речи: местоимение')
                    get_translate(elem, tr_list)
                elif elem['text'] == text and elem['pos'] == 'preposition':
                    tr_list.append(f'Слово {text}, как часть речи: предлог')
                    get_translate(elem, tr_list)
    return tr_list


class SiteApiInterface:

    @staticmethod
    def get_getLangs():
        return _getLangs

    @staticmethod
    def get_lookup():
        return _lookup

    @staticmethod
    def print_tr():
        return _print_translate


if __name__ == "__main__":
    _make_response()
    _getLangs()
    _lookup()
    _print_translate()
    genetate_all_items()
    get_translate()

    SiteApiInterface()
