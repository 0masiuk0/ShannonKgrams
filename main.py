import re
from collections import OrderedDict
from copy import deepcopy
from random import randint, choices



def build_dictionary(filepath, k):
    with open(filepath) as f:
        text = ""
        while new_line := f.readline():
            text +=  new_line.lower()

    # 1. Удаляем все пробелы/табы перед и после переноса строки (оставляем только \n)
    text = re.sub(r'[^\S\n]*\n[^\S\n]*', '\n', text)
    # 2. Множественные переносы строки -> один перенос
    text = re.sub(r'\n{2,}', '\n', text)
    # 3. Множественные пробельные символы (пробелы, табы) внутри строк -> один пробел
    text = re.sub(r'[^\S\n]+', ' ', text)

    kgrams = {}
    for k in range(1, k+1):
        start, finish = 0, k
        kgram_k = {}
        N = len(text) - 1
        while finish < N:
            n_plet = text[start:finish]
            kgram_k.setdefault(n_plet, {})
            letter = text[finish]
            kgram_k[n_plet].setdefault(letter, 0)
            kgram_k[n_plet][letter] += 1
            start += 1
            finish += 1



        #process dictionary
        for n_plet, weights_for_nplet in kgram_k.items():
            kgram_count = sum(weights_for_nplet.values())
            kgram_k[n_plet] = OrderedDict([k, v/kgram_count] for k, v in sorted(weights_for_nplet.items(), key=lambda t: t[1], reverse=True))

        kgrams[k] = kgram_k

    return kgrams

def generate_text(prompt, length, kgrams):
    kgram_lengths = sorted(kgrams.keys(), reverse=True)

    def find_last_ngram(text):
        for l in kgram_lengths:
            if len(text) >= l and text[-l:] in kgrams[l]:
                return text[-l:], l
        else:
            raise ValueError('Недостаочно данных для обучения')

    for _ in range(length):
        last_ngram, l = find_last_ngram(prompt)

        s = 0
        new_letter = choices(list(kgrams[l][last_ngram].keys()), list(kgrams[l][last_ngram].values()), k=1)[0]
        prompt += new_letter

    return prompt

if "__main__" == __name__:
    filename =  'ГУСТАВ ГАСФОРД - старики.txt'
    kgrams = build_dictionary(filename, 7)

    startr = 'станислав'
    result = generate_text(startr, 150, kgrams)
    print(result)

