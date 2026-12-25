# Exporta em PNG cada <div class="tela" data-nome="..."> de uma página. Uso: python exportar.py modelos/exemplo.html [pasta]
import os, re, shutil, subprocess, sys, tempfile
from PIL import Image
CHROME = shutil.which('chrome') or 'C:/Program Files/Google/Chrome/Application/chrome.exe'

def chrome(pagina, *opcoes, ancora=''):
    url = 'file:///' + os.path.abspath(pagina).replace('\\', '/') + ancora
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as perfil:
        return subprocess.run([CHROME, '--headless=new', '--user-data-dir=' + perfil, '--allow-file-access-from-files', '--hide-scrollbars',
                               '--virtual-time-budget=20000', *opcoes, url], capture_output=True, timeout=180, check=True).stdout.decode('utf-8', 'replace')

def foto(pagina, saida, larg, alt):
    """Tira a foto de uma página local, com fundo transparente."""
    chrome(pagina, '--default-background-color=00000000', f'--window-size={larg},{alt}', '--screenshot=' + os.path.abspath(saida))
    im = Image.open(saida); im.load()
    assert im.size == (larg, alt), f'tamanho errado: {im.size}'
    return im

if __name__ == '__main__':
    pag = sys.argv[1]; pasta = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(pag)[0] + '-png'
    os.makedirs(pasta, exist_ok=True)
    # as telas ficam empilhadas, sem espaço: basta saber a altura de cada uma
    dom = chrome(pag, '--dump-dom'); telas = re.findall(r'data-nome="([\w-]+)" data-alt="(\d+)"', dom)
    for e in re.findall(r'data-nome="([\w-]+)"[^>]*data-erro="([^"]*)"', dom): print('ATENÇÃO', *e)
    assert telas, 'nenhuma tela com data-nome e data-alt'
    # shortcut: o Chrome não fotografa além de ~16.000 px de altura; passou disso, divida em duas páginas
    assert sum(int(a) for _, a in telas) <= 16000, 'telas demais para uma página'
    tudo = os.path.join(pasta, '_' + os.path.basename(pag) + '.png'); im = foto(pag, tudo, 1080, sum(int(a) for _, a in telas)); y = 0
    for nome, a in telas:
        im.crop((0, y, 1080, y + int(a))).convert('RGB').save(os.path.join(pasta, nome + '.png')); y += int(a)
    os.remove(tudo); print(len(telas), 'telas em', pasta)
