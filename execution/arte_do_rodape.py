"""Desenha a arte do rodapé: a rua de uma empresa, em traço branco sobre o azul, com as mesmas peças das
plantas (escritório, galpão, caminhão, furgão, árvores). Pedido de 20/12/2026: uma arte embaixo das
informações do rodapé, em todas as páginas.

Uso: python3 execution/arte_do_rodape.py   grava rodape-arte.svg (computador) e rodape-arte-cel.svg (celular)

A arte é enfeite: entra pelo CSS (`.rodape::after`), sem texto e sem ser lida por leitor de tela.
"""
import os
from plantas_base import D, DEFS, arvore, pessoa, escritorio, galpao, caminhao, furgao, chao_linha

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def svg(d, largura, altura, topo):
    """Arquivo solto, com o fundo transparente: o azul vem do rodapé. Sem as fontes, porque não há texto."""
    corpo = ''.join(l for l in d.L if '<text' not in l)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {topo} {largura} {altura - topo}" '
            f'preserveAspectRatio="xMidYMax meet">' + DEFS + corpo + '</svg>')


def rua_pc():
    d = D()
    chao = 380
    chao_linha(d, -40, 2440, chao)
    arvore(d, 70, chao, 130)
    arvore(d, 150, chao, 96)
    fim = escritorio(d, 230, chao)
    pessoa(d, fim + 46, chao, 1)
    fim_g, doca, placa = galpao(d, fim + 110, chao, 9, 4)
    cam = caminhao(d, fim_g + 70, chao)
    arvore(d, fim_g + 530, chao, 140)
    pessoa(d, fim_g + 590, chao, 1)
    furgao(d, fim_g + 650, chao - 131, 1)
    arvore(d, 2290, chao, 110)
    arvore(d, 2360, chao, 150)
    return svg(d, 2400, 450, 0)


def rua_cel():
    d = D()
    chao = 380
    chao_linha(d, -40, 1240, chao)
    arvore(d, 40, chao, 110)
    fim_g, doca, placa = galpao(d, 100, chao, 7, 3)
    cam = caminhao(d, fim_g + 60, chao)
    pessoa(d, fim_g + 30, chao, 1)
    arvore(d, 1165, chao, 130)
    return svg(d, 1200, 450, 0)


if __name__ == '__main__':
    for nome, conteudo in (('rodape-arte.svg', rua_pc()), ('rodape-arte-cel.svg', rua_cel())):
        open(os.path.join(RAIZ, nome), 'w', encoding='utf-8').write(conteudo)
        print('gravado', nome, len(conteudo), 'bytes')
