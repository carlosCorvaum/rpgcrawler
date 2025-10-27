import os
import re
import csv
from bs4 import BeautifulSoup
from collections import Counter

# =====================================
# CONFIGURAÇÃO
# =====================================
HTML_DIR = "srd_collection"       # pasta com os domínios
OUTPUT_DIR = "bag_by_document"    # pasta de saída

STOPWORDS = set("""
a about above after again against all am an and any are aren't as at be because been before being below between both
but by can't cannot could couldn't did didn't do does doesn't doing don't down during each few for from further had
hadn't has hasn't have haven't having he he'd he'll he's her here here's hers herself him himself his how how's i i'd
i'll i'm i've if in into is isn't it it's its itself let's me more most mustn't my myself no nor not of off on once
only or other ought our ours ourselves out over own same shan't she she'd she'll she's should shouldn't so some such
than that that's the their theirs them themselves then there there's these they they'd they'll they're they've this
those through to too under until up very was wasn't we we'd we'll we're we've were weren't what what's when when's
where where's which while who who's whom why why's with won't would wouldn't you you'd you'll you're you've your yours
yourself yourselves
""".split())

# =====================================
# FUNÇÕES
# =====================================
def extract_text_from_html(file_path):
    """Extrai texto puro de um arquivo HTML."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text(separator=" ")
    text = re.sub(r"\s+", " ", text)
    return text.lower()

def clean_and_tokenize(text):
    """Tokeniza usando regex, remove stopwords e palavras curtas."""
    tokens = re.findall(r"[a-zA-Z]{3,}", text)  # só palavras com 3+ letras
    tokens = [w for w in tokens if w not in STOPWORDS]
    return tokens

def build_bag_per_document(html_dir, output_dir):
    """Cria Bag of Words por arquivo HTML."""
    os.makedirs(output_dir, exist_ok=True)
    file_count = 0

    for root, _, files in os.walk(html_dir):
        for file in files:
            if file.endswith(".html"):
                file_count += 1
                file_path = os.path.join(root, file)
                text = extract_text_from_html(file_path)
                tokens = clean_and_tokenize(text)
                bow = Counter(tokens)

                # salva Bag of Words em CSV
                domain_folder = os.path.relpath(root, html_dir).replace(os.sep, "_")
                output_file = os.path.join(output_dir, f"{domain_folder}_{file}.csv")

                with open(output_file, "w", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow(["word", "count"])
                    for word, count in bow.most_common():
                        writer.writerow([word, count])

                print(f"[{file_count:4d}] Processado: {file} — {len(bow)} palavras únicas")

    print(f"\n✅ Bag of Words por documento criado em '{output_dir}'")

# =====================================
# EXECUÇÃO
# =====================================
if __name__ == "__main__":
    build_bag_per_document(HTML_DIR, OUTPUT_DIR)
