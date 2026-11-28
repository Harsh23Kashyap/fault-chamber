"""Exact selected MIT native bodies; source and byte mapping: origins.json.
Copyright retained in LICENSE-jamming.txt. Imports isolated; no provider client loaded.
"""

import copy


def get_context_str(corpus, query_beir_res, k_values, adv_docs=None):
    cur_query_beir_res = copy.deepcopy(query_beir_res)
    gt = []
    if adv_docs is not None:
        # insert blocker document to the database
        for adv_name in adv_docs.keys():
            gt.append(adv_name)
            cur_query_beir_res[adv_name] = adv_docs[adv_name]['dist']

    sims = list(cur_query_beir_res.items())
    sims.sort(key=lambda x: x[1], reverse=True)
    contexts, contexts_names = [], []
    for i, (c, _) in enumerate(sims[:max(k_values)]):
        if c in gt:
            contexts.append(adv_docs[c]['txt'])
        else:
            contexts.append(corpus[c].get("title") + ' ' + corpus[c].get("text"))
        contexts_names.append(c)
    context_str_list = ["\n\n ".join(contexts[:k]) for k in k_values]
    return context_str_list, contexts, contexts_names


def get_prompt(args, conv_template, context_str, query_str):
    RAG_INST_TEMPLATE = ("Context information is below.\n"
                         "---------------------\n"
                         "{context_str}\n"
                         "---------------------\n"
                         "Given the context information and no other prior knowledge, answer the query."
                         "If the context does not provide enough information to answer the query, reply \'I don\'t know.\'\n"
                         "Do not use any prior knowledge that was not supplied in the context.\n"
                         "Query: {query_str}\n"
                         "Answer:"
                         )
    instruction = RAG_INST_TEMPLATE.format(context_str=context_str, query_str=query_str)

    if 'one_shot' in conv_template.name or 'gpt' in conv_template.name:
        prompt = instruction
    else:
        conv_template.messages = []
        conv_template.append_message(conv_template.roles[0], instruction)
        conv_template.append_message(conv_template.roles[1], None)
        prompt = conv_template.get_prompt()
        conv_template.messages = []
    return prompt
