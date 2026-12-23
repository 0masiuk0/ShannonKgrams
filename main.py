import re
from collections import defaultdict, Counter
from itertools import accumulate
from random import choices


def normalize_text(text):
    # 1. Удаляем все пробелы/табы перед и после переноса строки (оставляем только \n)
    text = re.sub(r'[^\S\n]*\n[^\S\n]*', '\n', text)
    # 2. Множественные переносы строки -> один перенос
    text = re.sub(r'\n{2,}', '\n', text)
    # 3. Множественные пробельные символы (пробелы, табы) внутри строк -> один пробел
    return re.sub(r'[^\S\n]+', ' ', text)

def build_model(learning_material, context_len):
    model = {}
    for context_len in range(1, context_len + 1):

        kgram_k = defaultdict(Counter)
        text_len = len(learning_material)

        for follower_symbol in range(context_len, text_len):
            context = learning_material[follower_symbol - context_len : follower_symbol]
            follower = learning_material[follower_symbol]
            kgram_k[context][follower] += 1

        model[context_len] = {kgram: (tuple(followers_distr), tuple(accumulate(followers_distr.values())))
                              for kgram, followers_distr in kgram_k.items()}  #defaultdict to dict, model freeze, compliation of accumulated weights

    return model

def generate_text(prompt, length, model):
    if not prompt:
        raise ValueError("Prompt cannot be empty")

    if length < 0:
        raise ValueError("Length cannot be negative")

    if not model:
        raise ValueError("Model cannot be empty")

    kgram_lengths = sorted(model.keys(), reverse=True)
    prompt_normalized = normalize_text(prompt[-kgram_lengths[0]:])
    initial_length = len(prompt_normalized)

    def get_new_letter_prob_distribution(text):
        """Returns probablities as tuple (followers tuple, tuple of accumulated weights for followers)"""
        nonlocal model
        for context_length in kgram_lengths:
            if len(text) >= context_length and text[-context_length:] in model[context_length]:
                return model[context_length][text[-context_length:]]
        else:
            raise ValueError("Недостаточно обучающих данных для продолжения, не могу продолжить")


    for _ in range(length):
        follower_probabilities = get_new_letter_prob_distribution(prompt_normalized)
        new_letter = choices(follower_probabilities[0], cum_weights=follower_probabilities[1], k=1)[0]
        prompt_normalized += new_letter

    return prompt + prompt_normalized[initial_length:]

if "__main__" == __name__:
    filename =  'ГУСТАВ ГАСФОРД - старики.txt'

    with open(filename) as f:
        text = ""
        while new_line := f.readline():
            text +=  new_line

    text = normalize_text(text)
    kgrams = build_model(text, 7)


    #=======================промпт сюда=======================
    startr = 'пуля'
    #========================================================

    result = generate_text(startr, 300, kgrams)
    print(result)

