from enum import IntEnum
import re
from typing import List


class InvalidArgumentException(Exception):
    pass


vowels = 'аеёиоуыэюя'
sonorant = 'йлмнр'
media = 'бвгджз'
voiceless = 'кпстфхцчшщ'
sign = 'ьъ'


SoundType = IntEnum('SoundType', [('voiceless', 1),
                                  ('media', 2),
                                  ('sonorant', 3),
                                  ('vowel', 4)])


def _get_type(letter: str) -> SoundType:
    if letter in voiceless:
        return SoundType.voiceless
    elif letter in media:
        return SoundType.media
    elif letter in sonorant:
        return SoundType.sonorant
    elif letter in vowels:
        return SoundType.vowel
    else:
        raise InvalidArgumentException(f"'{letter}' is neither vowel nor consonant.")


def prepare(text: str) -> str:
    return re.sub(r'[^а-яё]', '', text.lower())


def draft_split(word: str) -> List[str]:
    """
    Splits the input string into parts.
    Each part except last one ends with a vowel.

    :param word: string for processing;
    :returns: list of parts.
    """
    def repl(m: re.Match):
        return m.group(1) + ' '

    parts = re.sub(rf'([{vowels}])', repl, word)
    return parts.split()


def _contains_vowel(syllable: str) -> bool:
    return any(s in syllable for s in vowels)


def _consonant_separation_pos(syllable: str) -> int:
    """
    Search for a sequence of consonants in the input
    and determines how it should be splitted between syllables
    (if it should).

    :param syllable: string to search in;
    :returns: position in the input that corresponds
    to the middle point of the sequence,
    or -1 if the sequence was not found.
    """
    if re.match(rf'й[{voiceless + media + sonorant}]', syllable):
        return 1
    match = re.match(rf'(?:\w*)([{media + sonorant}])[{sign}]?([{voiceless + media}])', syllable)
    if match and _get_type(match.group(2)) < _get_type(match.group(1)):
        return match.end() - 1
    return -1


def _shift(syllables: List[str], index: int, pos: int = 1) -> None:
    """
    Transfer a substring from the target item in the list to the previous one.

    :param syllables: list of strings;
    :param index: index of the tdrget item in the list;
    :param pos: length of a substring that would be transferred.
    """
    if pos < 1:
        return
    syllables[index-1] += syllables[index][:pos]
    syllables[index] = syllables[index][pos:]


def analyze(syllables: List[str], index: int = 1) -> None:
    """
    Move letters between syllables based on the rules.

    :param syllables: list of word syllables;
    :param index: index of the target syllable in the list.
    """

    pos = _consonant_separation_pos(syllables[index])
    if pos != -1:
        _shift(syllables, index, pos)
    if index == len(syllables) - 1:
        if not _contains_vowel(syllables[-1]):
            last = syllables.pop()
            syllables[-1] += last
    else:
        analyze(syllables, index + 1)


def split_word(word: str) -> List[str]:
    """
    Split single word to syllables.

    :param word: string representing Russian word
    :returns: list of strings for syllables
    """
    word = prepare(word)
    syllables = draft_split(word)
    if len(syllables) > 1:
        analyze(syllables)
    return syllables


def split_words(words: List[str]) -> List[str]:
    """
    Split the words in list to contiguous list of sillables
    and word separators (single space chars).

    :param words: list of words;
    :return: list of tokens - syllables and spaces
    """
    tokens = []
    for word in words:
        sx = split_word(word)
        if len(tokens) > 0:
            tokens.append(' ')
        tokens.extend(sx)
    return tokens
