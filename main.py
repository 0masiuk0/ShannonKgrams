import re
from collections import defaultdict, Counter
from random import choices

def normalize_text(text):
    # 1. Удаляем все пробелы/табы перед и после переноса строки (оставляем только \n)
    text = re.sub(r'[^\S\n]*\n[^\S\n]*', '\n', text)
    # 2. Множественные переносы строки -> один перенос
    text = re.sub(r'\n{2,}', '\n', text)
    # 3. Множественные пробельные символы (пробелы, табы) внутри строк -> один пробел
    return re.sub(r'[^\S\n]+', ' ', text)

def build_model(learning_material, k):
    model = {}
    for k in range(1, k+1):
        start, finish = 0, k
        kgram_k = defaultdict(Counter)
        text_length = len(learning_material)

        while finish < text_length:
            context = learning_material[start:finish]
            follower = learning_material[finish]
            kgram_k[context][follower] += 1

            start += 1
            finish += 1

        model[k] = kgram_k

    return model

def generate_text(prompt, length, model):
    if prompt == "":
        return "{!Пустой промпт!}"

    kgram_lengths = sorted(model.keys(), reverse=True)
    prompt_normalized = normalize_text(prompt[max(-len(prompt), -kgram_lengths[0]):])

    def find_last_ngram(text):
        for l in kgram_lengths:
            if len(text) >= l and text[-l:] in model[l]:
                return text[-l:], l
        else:
            raise ValueError()

    try:
        for _ in range(length):
            last_ngram, l = find_last_ngram(prompt_normalized)

            s = 0
            new_letter = choices(list(model[l][last_ngram].keys()), list(model[l][last_ngram].values()), k=1)[0]
            prompt_normalized += new_letter
    except ValueError:
        prompt_normalized += "{!Недостаточно обучающих данных для продолжения, не могу продолжить!}"

    return prompt + prompt_normalized[len(prompt):]

if "__main__" == __name__:
    filename =  'ГУСТАВ ГАСФОРД - старики.txt'

    with open(filename) as f:
        text = ""
        while new_line := f.readline():
            text +=  new_line

    kgrams = build_model(text, 7)


    #=======================промпт сюда=======================
    startr = 'пуля'
    #========================================================

    result = generate_text(startr, 300, kgrams)
    print(result)

