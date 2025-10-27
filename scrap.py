
import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess


start_urls = [
# SRD e sites oficiais ou semi-oficiais
    "https://www.5esrd.com/",
    "https://pf2.d20pfsrd.com/",
    "https://www.d20pfsrd.com/",
    "https://www.starjammersrd.com/",
    "https://www.traveller-srd.com/",
    "https://www.dungeonworldsrd.com/",
    "https://www.13thagesrd.com/",
    "https://www.d20herosrd.com/",
    "https://gumshoesrd.opengamingnetwork.com/",
    "https://fatecoresrd.opengamingnetwork.com/",
    "https://fudgesrd.opengamingnetwork.com/",
    "https://d20animesrd.opengamingnetwork.com/",


    # Plataformas oficiais e grandes bases de dados D&D
    "https://www.dndbeyond.com/",
    "https://roll20.net/compendium/dnd5e/",
    "https://homebrewery.naturalcrit.com/",
    "https://2e.aonprd.com/",
    "https://www.dandwiki.com/wiki/Main_Page",
    "https://koboldpress.com/",
    "https://www.dmsguild.com/",
    "https://media.wizards.com/2016/downloads/DND/SRD-OGL_V5.1.pdf",  

    # Outros SRDs e recursos para RPGs variados e D&D alternativo
    "https://www.worldanvil.com/",
    "https://www.fantasygrounds.com/store/",
    "https://www.enworld.org/",
    "https://www.dnd-spells.com/",
    "https://www.d20srd.org/",
    "https://www.gmbinder.com/",
    "https://www.adventurersleague.org/",
    "https://www.rpgnow.com/",
    "https://www.libramancer.com/",
    "https://www.onenote.com/srd",                


    # Wikis e bases de dados colaborativas
    "https://forgottenrealms.fandom.com/wiki/Forgotten_Realms_Wiki",
    "https://dungeonsdragons.fandom.com/wiki/Dungeons_%26_Dragons_Wiki",
    "https://roll20.net/compendium/dnd5e/Spells",
    "https://roll20.net/compendium/dnd5e/Monsters",
    "https://www.worldanvil.com/w/the-battle-catalyst/a/srd",


    # Comunidades e fóruns que possuem bases ricas
    "https://www.enworld.org/",
    "https://rpg.stackexchange.com/",
    "https://www.reddit.com/r/DnD/",
    "https://www.reddit.com/r/DnDBehindTheScreen/",


    # Mais SRDs alternativos e focados em itens/magia
    "https://myth-weavers.com/",
    "https://www.d20srd.org/indexes/magicItems.htm",
    "https://open5e.com/",
    "https://5thsrd.org/",
    "https://5e.tools/",


    # Repositórios de conteúdo caseiro
    "https://homebrewery.naturalcrit.com/",
    "https://gmbinder.com/",
    "https://www.dmsguild.com/browse.php?filters=0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0&filters-selections=0",


    # Outros sites e SRDs para jogos similares
    "https://shadowrun.gamepedia.com/Shadowrun_Wiki",
    "https://www.starwars5e.com/",
    "https://wrathofdragonsrd.com/",
    "https://alienrpg.com/",
    "https://www.numenera.com/",


    # Mais SRDs e repositórios públicos
    "https://openlegendrpg.com/",
    "https://www.fantasygrounds.com/forums/",
    "https://www.drivethrurpg.com/",
    "https://myth-weavers.com/"

]

allowed_domains = set(urlparse(url).netloc for url in start_urls)


def fetch_page(current_url, output_dir):
    """Baixa e salva uma página individual."""
    try:
        headers = {'User-Agent': 'GrimorioDigital-RI-Crawler/1.0 (Academic Project; corvaum@exemplo.com)'}
        response = requests.get(current_url, headers=headers, timeout=10)
        if response.status_code != 200:
            return None

        path_slug = urlparse(current_url).path.strip('/').replace('/', '_') or "index"
        filename = f"{path_slug}.html"
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(response.text)

        # Extrai novos links
        soup = BeautifulSoup(response.text, 'html.parser')
        new_links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            absolute_url = urljoin(current_url, href).split('#')[0]
            domain = urlparse(absolute_url).netloc
            if domain in allowed_domains:
                new_links.append(absolute_url)
        return new_links

    except Exception as e:
        print(f"[ERRO] {current_url}: {e}")
        return None


def grimorio_crawler(domain_url, max_pages=40000, output_dir="srd_collection", max_workers=10):
    """Crawler multi-thread para um único domínio."""
    domain = urlparse(domain_url).netloc
    domain_dir = os.path.join(output_dir, domain.replace('.', '_'))
    os.makedirs(domain_dir, exist_ok=True)

    visited = set()
    to_visit = [domain_url]
    total_pages = 0

    print(f"\n--- Coletando domínio {domain} ---")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        while to_visit and total_pages < max_pages:
            futures = {executor.submit(fetch_page, url, domain_dir): url for url in to_visit[:max_workers]}
            to_visit = []  # limpa a fila

            for future in as_completed(futures):
                url = futures[future]
                result = future.result()
                visited.add(url)
                total_pages += 1

                if result:
                    for new_url in result:
                        if new_url not in visited:
                            to_visit.append(new_url)

                print(f"[{domain}] Páginas coletadas: {total_pages}", end='\r')
                if total_pages >= max_pages:
                    break

    print(f"\n--- {domain} finalizado ({total_pages} páginas) ---")


def run_all_domains():
    """Executa um subprocesso para cada domínio."""
    processes = []
    for url in start_urls:
        cmd = ["python", __file__, url]  # roda este mesmo script, passando o domínio
        p = subprocess.Popen(cmd)
        processes.append(p)

    for p in processes:
        p.wait()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        # Modo subprocess: roda apenas para 1 domínio
        grimorio_crawler(sys.argv[1])
    else:
        # Modo principal: lança subprocessos paralelos
        run_all_domains()
    print("T+")