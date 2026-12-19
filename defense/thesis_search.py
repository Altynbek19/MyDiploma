import re


def find_thesis_passages(thesis_text, query, limit=3):
    query_words = set(re.findall(r"\w+", query.casefold()))
    if not query_words:
        return []

    pages = re.split(r"(?m)^Page (\d+)\n", thesis_text)
    matches = []

    for page_number, page_text in zip(pages[1::2], pages[2::2]):
        # Join PDF line breaks and keep the page number with each excerpt.
        words = page_text.split()
        for start in range(0, len(words), 65):
            excerpt = " ".join(words[start : start + 80])
            excerpt_words = set(re.findall(r"\w+", excerpt.casefold()))
            score = len(query_words & excerpt_words)

            if score:
                matches.append({
                    "page": int(page_number),
                    "text": excerpt,
                    "score": score,
                })

    matches.sort(key=lambda match: (-match["score"], match["page"]))
    return matches[:limit]

def find_presentation_passages(thesis_text, transcript):
    common_words = {
        "about", "also", "answer", "defense", "diploma", "first",
        "from", "have", "just", "presentation", "project", "test",
        "that", "their", "these", "they", "this", "using", "were",
        "what", "when", "which", "will", "with", "would", "for",
    }

    words = re.findall(r"[^\W\d_]+", transcript.casefold())
    keywords = {
        word for word in words
        if len(word) >= 3 and word not in common_words
    }

    return find_thesis_passages(thesis_text, " ".join(sorted(keywords)))