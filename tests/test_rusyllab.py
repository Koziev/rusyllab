import pytest
from rusyllab.rusyllab import InvalidArgumentException
from rusyllab.rusyllab import SoundType
from rusyllab.rusyllab import _get_type, _consonant_separation_pos, _shift
from rusyllab.rusyllab import analyze, draft_split, prepare
from rusyllab.rusyllab import split_word, split_words


@pytest.fixture
def syllables_list():
    return ['абв', 'где']


@pytest.mark.parametrize('letter, sound_type', [('а', SoundType.vowel),
                                                ('в', SoundType.media),
                                                ('м', SoundType.sonorant),
                                                ('ф', SoundType.voiceless)])
def test_sound_type(letter, sound_type):
    assert _get_type(letter) == sound_type

@pytest.mark.parametrize('sign', ['ь', 'ъ'])
def test_exception_if_not_sound(sign):
    with pytest.raises(InvalidArgumentException):
        _get_type(sign)

@pytest.mark.parametrize('word, expected', [('По-разному!', 'поразному'),
                                            ('1_тёмно-васильковый', 'тёмновасильковый'),
                                            ('СмеШаннЫй*РегИстр', 'смешанныйрегистр')])
def test_prepare(word, expected):
    assert prepare(word) == expected


def test_prepare_with_empty_string():
    assert prepare('') == ''

@pytest.mark.parametrize('word, expected', [('нормальный', ['но', 'рма', 'льны', 'й']),
                                           ('процесс', ['про', 'це', 'сс']),
                                           ('колесо', ['ко', 'ле', 'со'])]
                        )
def test_draft_split(word, expected):
    assert draft_split(word) == expected


def test_draft_split_with_empty_string():
    assert len(draft_split('')) < 2


@pytest.mark.parametrize('syllable, pos', [('рта', 1),
                                           ('кста', -1),
                                           ('йста', 1),
                                           ('льст', 2),
                                           ('', -1)]
                        )
def test_consonant_combination(syllable: str, pos: int):
    assert _consonant_separation_pos(syllable) == pos


def test_shift_with_default_pos(syllables_list):
    _shift(syllables_list, 1)
    assert syllables_list == ['абвг', 'де']


def test_shift_with_explicit_pos(syllables_list):
    _shift(syllables_list, 1, 2)
    assert syllables_list == ['абвгд', 'е']


def test_analyze_not_changed():
    syllables = ['ра', 'бо', 'та']
    analyze(syllables)
    assert syllables == ['ра', 'бо', 'та']


def test_analyze_last_part_without_vowels():
    syllables = ['ко', 'мпро', 'ми', 'сс']
    analyze(syllables)
    assert syllables[-1] == 'мисс'


@pytest.mark.integration
def test_analyze_consonant_after_y():
    syllables = ['та', 'йна']
    analyze(syllables)
    assert syllables == ['тай', 'на']


@pytest.mark.parametrize('initial, expected',
                         [(['ква', 'рта', 'л'], ['квар', 'тал']),
                          (['те', 'нни', 'с'], ['те', 'ннис']),
                          (['по', 'лька'], ['поль', 'ка'])])
@pytest.mark.integration
def test_analyze_consonants_combination(initial, expected):
    analyze(initial)
    assert initial == expected


@pytest.mark.parametrize('initial, expected',
                         [('молоко', ['мо', 'ло', 'ко']),
                          ('уезжать', ['у', 'е', 'зжать']),
                          ('майка', ['май', 'ка']),
                          ('тигр', ['тигр']),
                          ('объект', ['о', 'бъект']),
                          ('ёж', ['ёж']),
                          ('повстречаться', ['пов', 'стре', 'ча', 'ться'])])
@pytest.mark.integration
def test_split_word(initial, expected):
    assert split_word(initial) == expected

@pytest.mark.parametrize('letter', ['ь', 'а', 'л'])
@pytest.mark.integration
def test_split_word_single_letter(letter):
    assert split_word(letter) == [letter]


@pytest.mark.integration
def test_split_word_empty():
    assert split_word('') == []

@pytest.mark.parametrize('words, expected',
                         [(['стараться', 'сделать'], ['ста', 'ра', 'ться', ' ', 'сде', 'лать']),
                          (['слово'], ['сло', 'во']),
                          (['снежный', 'барс'], ['сне', 'жный', ' ', 'барс'])])
@pytest.mark.integration
def test_split_words(words, expected):
    assert split_words(words) == expected


@pytest.mark.integration
def test_split_words_empty():
    assert split_words([]) == []
    assert split_words(['', '']) == []