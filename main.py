import re
from collections import defaultdict, Counter
from itertools import accumulate
from random import choices


def normalize_text(text):
    """
    Collapse consecutive whitespace characters.

    Preserve single newlines and remove surrounding
    horizontal whitespace.

    Preserve capitalization and punctuation.
    """
    text = re.sub(r'[^\S\n]*\n[^\S\n]*', '\n', text)
    text = re.sub(r'\n{2,}', '\n', text)
    return re.sub(r'[^\S\n]+', ' ', text)


def build_model(training_material, max_context_len):
    def compile_distribution(follower_counts):
        followers = tuple(follower_counts)
        cumulative_weights = tuple(accumulate(follower_counts.values()))

        return followers, cumulative_weights

    if max_context_len < 1:
        raise ValueError("Max context length shall be positive")

    model = {}
    text_len = len(training_material)
    for context_len in range(1, max_context_len + 1):
        model_order_l = defaultdict(Counter)

        for follower_index in range(context_len, text_len):
            context = training_material[follower_index - context_len: follower_index]
            follower = training_material[follower_index]
            model_order_l[context][follower] += 1

        # defaultdict to dict, model freeze, compliation of accumulated weights
        model[context_len] = {context: compile_distribution(follower_counts) for context, follower_counts in
                              model_order_l.items()}

    return model


class NotEnoughTrainingError(Exception):
    pass


def generate_text(prompt, length, model):
    if not prompt:
        raise ValueError("Prompt cannot be empty")

    if length < 0:
        raise ValueError("Length cannot be negative")

    if not model:
        raise ValueError("Model cannot be empty")

    context_lengths = sorted(model.keys(), reverse=True)
    starter_and_generation = normalize_text(prompt)[-context_lengths[0]:]
    initial_length = len(starter_and_generation)

    def find_distribution(text):
        """Returns probablities as tuple (followers tuple, tuple of accumulated weights for followers)"""
        for context_length in range(min(len(text), context_lengths[0]), 0, -1):
            context = text[-context_length:]
            if distribution := model[context_length].get(context):
                return distribution[0], distribution[1]

        raise NotEnoughTrainingError()

    try:
        for _ in range(length):
            followers, follower_cumulative_weights = find_distribution(starter_and_generation)
            new_letter = choices(followers, cum_weights=follower_cumulative_weights, k=1)[0]
            starter_and_generation += new_letter
    except NotEnoughTrainingError:
        return "Недостаточно учебных данных, чтобы найти продолжение после:\n"+prompt + starter_and_generation[initial_length:]

    return prompt + starter_and_generation[initial_length:]


if "__main__" == __name__:
    filename = 'ГУСТАВ ГАСФОРД - старики.txt'

    with open(filename) as file:
        text = file.read()

    text = normalize_text(text)
    kgrams = build_model(text, 7)

    # =======================промпт сюда=======================
    startr = 'пуля'
    # ========================================================

    result = generate_text(startr, 300, kgrams)
    print(result)
