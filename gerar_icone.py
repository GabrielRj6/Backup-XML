# -*- coding: utf-8 -*-
"""
Script auxiliar para gerar o arquivo de ícone (.ico) a partir de uma imagem PNG.
Execute este script uma vez antes de gerar o .exe com PyInstaller.

Requer: pip install Pillow
"""

from PIL import Image
import os
import sys

def gerar_icone():
    """Gera o arquivo backup_xml.ico a partir do PNG."""
    # Procura o PNG na mesma pasta
    pasta_script = os.path.dirname(os.path.abspath(__file__))
    
    # Tenta encontrar qualquer imagem PNG na pasta
    png_encontrado = None
    for arquivo in os.listdir(pasta_script):
        if arquivo.lower().endswith(".png"):
            png_encontrado = os.path.join(pasta_script, arquivo)
            break
    
    if not png_encontrado:
        print("Nenhum arquivo PNG encontrado na pasta.")
        print("Coloque uma imagem PNG na mesma pasta deste script.")
        
        # Gera um ícone padrão simples
        print("\nGerando ícone padrão...")
        img = Image.new('RGBA', (256, 256), (26, 26, 46, 255))
        
        # Desenha um retângulo simples representando uma pasta
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img)
        
        # Pasta (fundo)
        draw.rounded_rectangle([40, 80, 216, 200], radius=10, fill=(15, 52, 96, 255))
        # Aba da pasta
        draw.rounded_rectangle([40, 60, 120, 90], radius=8, fill=(15, 52, 96, 255))
        # Símbolo de zip (seta)
        draw.polygon([(128, 110), (160, 150), (96, 150)], fill=(233, 69, 96, 255))
        draw.rectangle([118, 150, 138, 190], fill=(233, 69, 96, 255))
        
        png_encontrado = os.path.join(pasta_script, "icone_temp.png")
        img.save(png_encontrado)
    
    # Abre a imagem e converte para .ico
    img = Image.open(png_encontrado)
    
    # Gera múltiplos tamanhos para o ICO
    tamanhos = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    
    caminho_ico = os.path.join(pasta_script, "backup_xml.ico")
    img.save(caminho_ico, format='ICO', sizes=tamanhos)
    
    print(f"✓ Ícone gerado com sucesso: {caminho_ico}")
    
    # Remove temp se foi criado
    temp = os.path.join(pasta_script, "icone_temp.png")
    if os.path.exists(temp):
        os.remove(temp)
    
    return caminho_ico

if __name__ == "__main__":
    gerar_icone()
