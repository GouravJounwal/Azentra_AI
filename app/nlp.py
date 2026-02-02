from typing import List, Tuple
from app.models import Document, Entity, Keyword
from sqlalchemy.orm import Session
import spacy

nlp = spacy.load("en_core_web_sm")

def extract_from_text(text: str):
    doc = nlp(text)
    entities = [
        {"text": ent.text, "label": ent.label_, "start_char": ent.start_char, "end_char": ent.end_char}
        for ent in doc.ents
    ]

    # simple keyword strategy: noun chunks + top lemmas of nouns
    keywords = []
    seen = set()
    for nc in doc.noun_chunks:
        k = nc.text.strip()
        if k and k.lower() not in seen:
            seen.add(k.lower())
            keywords.append({"keyword": k, "lemma": " ".join([t.lemma_ for t in nc if t.pos_ != "DET"]), "pos": nc.root.pos_})

    # fallback: use nouns if no noun_chunks
    if not keywords:
        for token in doc:
            if token.pos_ in {"NOUN", "PROPN"} and token.lemma_ and token.text.lower() not in seen:
                seen.add(token.text.lower())
                keywords.append({"keyword": token.text, "lemma": token.lemma_, "pos": token.pos_})

    return {"entities": entities, "keywords": keywords}
