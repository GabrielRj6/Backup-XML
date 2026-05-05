# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════╗
║            BACKUP XML - Compactador Mensal Automático         ║
║                                                               ║
║  Programa para compactar automaticamente as pastas de XML     ║
║  do mês anterior, organizadas por CNPJ.                       ║
║                                                               ║
║  Autor: Gerado automaticamente                                ║
║  Versão: 1.0                                                  ║
║  Python: 3.x | Interface: Tkinter | Compactação: zipfile      ║
╚═══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import zipfile
import logging
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime, date
from pathlib import Path
from collections import namedtuple

# ═══════════════════════════════════════════════════════════════
# CONSTANTES E CONFIGURAÇÃO
# ═══════════════════════════════════════════════════════════════

# Caminho padrão da pasta de XMLs
CAMINHO_PADRAO = r"C:\Consysa\DFe"

# Arquivo de configuração para salvar a última pasta usada
ARQUIVO_CONFIG = os.path.join(os.path.expanduser("~"), ".backup_xml_config.json")

# Arquivo de log
ARQUIVO_LOG = os.path.join(os.path.expanduser("~"), "Desktop", "backup_xml_log.txt")

# Cores do tema (moderno e limpo)
COR_FUNDO = "#1a1a2e"          # Fundo principal (azul escuro)
COR_FUNDO_CLARO = "#16213e"    # Fundo secundário
COR_PRIMARIA = "#0f3460"       # Cor primária (azul)
COR_ACENTO = "#e94560"         # Cor de acento (vermelho/rosa)
COR_SUCESSO = "#00b894"        # Verde sucesso
COR_ALERTA = "#fdcb6e"         # Amarelo alerta
COR_ERRO = "#d63031"           # Vermelho erro
COR_TEXTO = "#ffffff"          # Texto branco
COR_TEXTO_SEC = "#a0a0b0"      # Texto secundário
COR_BOTAO = "#0f3460"          # Botão padrão
COR_BOTAO_HOVER = "#1a5276"    # Botão hover
COR_BOTAO_PRINCIPAL = "#e94560"  # Botão principal
COR_BOTAO_PRINCIPAL_HOVER = "#c0392b"  # Botão principal hover
COR_ENTRADA = "#16213e"        # Campo de entrada
COR_BORDA = "#2c3e6b"          # Bordas

# Resultado do processamento de cada CNPJ
ResultadoCNPJ = namedtuple("ResultadoCNPJ", ["cnpj", "sucesso", "mensagem", "caminho_zip"])


# ═══════════════════════════════════════════════════════════════
# CONFIGURAÇÃO DE LOG
# ═══════════════════════════════════════════════════════════════

def configurar_log():
    """Configura o sistema de log para arquivo e console."""
    # Garante que o diretório do log existe
    log_dir = os.path.dirname(ARQUIVO_LOG)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(ARQUIVO_LOG, encoding="utf-8"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger("BackupXML")


logger = configurar_log()


# ═══════════════════════════════════════════════════════════════
# FUNÇÕES DE CONFIGURAÇÃO
# ═══════════════════════════════════════════════════════════════

def carregar_config():
    """Carrega a configuração salva (última pasta usada)."""
    try:
        if os.path.exists(ARQUIVO_CONFIG):
            with open(ARQUIVO_CONFIG, "r", encoding="utf-8") as f:
                config = json.load(f)
                return config.get("ultimo_caminho", CAMINHO_PADRAO)
    except Exception as e:
        logger.warning(f"Não foi possível carregar configuração: {e}")
    return CAMINHO_PADRAO


def salvar_config(caminho):
    """Salva a configuração (última pasta usada)."""
    try:
        config = {"ultimo_caminho": caminho}
        with open(ARQUIVO_CONFIG, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        logger.info(f"Configuração salva: {caminho}")
    except Exception as e:
        logger.warning(f"Não foi possível salvar configuração: {e}")


# ═══════════════════════════════════════════════════════════════
# FUNÇÕES DE LÓGICA DE NEGÓCIO
# ═══════════════════════════════════════════════════════════════

def obter_mes_anterior():
    """
    Retorna o ano e mês anterior no formato AAAAMM.
    
    Exemplos:
        - Se hoje é Março/2026 → retorna "202602"
        - Se hoje é Janeiro/2026 → retorna "202512"
    """
    hoje = date.today()
    if hoje.month == 1:
        # Janeiro → Dezembro do ano anterior
        ano = hoje.year - 1
        mes = 12
    else:
        ano = hoje.year
        mes = hoje.month - 1
    
    return f"{ano}{mes:02d}"


def obter_nome_mes(aaaamm):
    """Retorna o nome do mês em português a partir do formato AAAAMM."""
    meses = {
        "01": "Janeiro", "02": "Fevereiro", "03": "Março",
        "04": "Abril", "05": "Maio", "06": "Junho",
        "07": "Julho", "08": "Agosto", "09": "Setembro",
        "10": "Outubro", "11": "Novembro", "12": "Dezembro"
    }
    mes = aaaamm[4:6]
    ano = aaaamm[:4]
    nome_mes = meses.get(mes, "Desconhecido")
    return f"{nome_mes}/{ano}"


def obter_desktop():
    """Retorna o caminho da Área de Trabalho do usuário."""
    # Tenta múltiplas abordagens para encontrar o Desktop
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    if os.path.exists(desktop):
        return desktop
    
    # Tenta em português
    desktop_pt = os.path.join(os.path.expanduser("~"), "Área de Trabalho")
    if os.path.exists(desktop_pt):
        return desktop_pt
    
    # Fallback: usa a pasta do usuário
    return os.path.expanduser("~")


def listar_cnpjs(caminho_base):
    """
    Lista todas as pastas de CNPJ dentro do diretório base.
    Retorna uma lista de tuplas (nome_pasta, caminho_completo).
    """
    cnpjs = []
    try:
        for item in os.listdir(caminho_base):
            caminho_item = os.path.join(caminho_base, item)
            if os.path.isdir(caminho_item):
                # Verifica se parece ser um CNPJ (somente dígitos, 14 caracteres)
                # Mas aceita qualquer pasta para flexibilidade
                cnpjs.append((item, caminho_item))
    except PermissionError:
        logger.error(f"Sem permissão para acessar: {caminho_base}")
    except Exception as e:
        logger.error(f"Erro ao listar diretórios: {e}")
    
    return cnpjs


def compactar_pasta(caminho_pasta, caminho_zip):
    """
    Compacta uma pasta inteira em um arquivo .zip.
    
    Args:
        caminho_pasta: Caminho da pasta a ser compactada
        caminho_zip: Caminho do arquivo .zip de saída
    
    Returns:
        Número de arquivos compactados
    """
    contador = 0
    with zipfile.ZipFile(caminho_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
        for raiz, dirs, arquivos in os.walk(caminho_pasta):
            for arquivo in arquivos:
                caminho_arquivo = os.path.join(raiz, arquivo)
                # Nome relativo dentro do ZIP
                nome_no_zip = os.path.relpath(caminho_arquivo, os.path.dirname(caminho_pasta))
                zf.write(caminho_arquivo, nome_no_zip)
                contador += 1
    
    return contador


def executar_backup(caminho_base, callback_progresso=None, callback_status=None):
    """
    Executa o backup de todas as pastas do mês anterior.
    
    Args:
        caminho_base: Caminho base onde estão as pastas de CNPJ
        callback_progresso: Função callback para atualizar progresso (valor, maximo)
        callback_status: Função callback para atualizar mensagem de status
    
    Returns:
        Lista de ResultadoCNPJ com o resultado de cada processamento
    """
    mes_anterior = obter_mes_anterior()
    nome_mes = obter_nome_mes(mes_anterior)
    desktop = obter_desktop()
    resultados = []
    
    logger.info(f"═══ INÍCIO DO BACKUP ═══")
    logger.info(f"Mês de referência: {nome_mes} ({mes_anterior})")
    logger.info(f"Pasta base: {caminho_base}")
    logger.info(f"Destino: {desktop}")
    
    if callback_status:
        callback_status(f"Buscando pastas de CNPJ em {caminho_base}...")
    
    # Lista todos os CNPJs
    cnpjs = listar_cnpjs(caminho_base)
    
    if not cnpjs:
        logger.warning("Nenhuma pasta de CNPJ encontrada.")
        if callback_status:
            callback_status("Nenhuma pasta válida encontrada.")
        return resultados
    
    total = len(cnpjs)
    logger.info(f"Encontradas {total} pastas de CNPJ")
    
    if callback_progresso:
        callback_progresso(0, total)
    
    for i, (cnpj, caminho_cnpj) in enumerate(cnpjs):
        if callback_status:
            callback_status(f"Processando {cnpj}... ({i+1}/{total})")
        
        # Verifica se a pasta do mês anterior existe
        caminho_mes = os.path.join(caminho_cnpj, mes_anterior)
        
        if not os.path.exists(caminho_mes):
            # Pasta do mês anterior não encontrada → ignora
            resultado = ResultadoCNPJ(
                cnpj=cnpj,
                sucesso=False,
                mensagem=f"Pasta {mes_anterior} não encontrada",
                caminho_zip=None
            )
            resultados.append(resultado)
            logger.info(f"  [{cnpj}] Ignorado - pasta {mes_anterior} não encontrada")
            
            if callback_progresso:
                callback_progresso(i + 1, total)
            continue
        
        if not os.path.isdir(caminho_mes):
            resultado = ResultadoCNPJ(
                cnpj=cnpj,
                sucesso=False,
                mensagem=f"{mes_anterior} não é uma pasta",
                caminho_zip=None
            )
            resultados.append(resultado)
            logger.warning(f"  [{cnpj}] {mes_anterior} não é uma pasta válida")
            
            if callback_progresso:
                callback_progresso(i + 1, total)
            continue
        
        # Gera o nome do arquivo ZIP
        nome_zip = f"Backup_XML_{cnpj}_{mes_anterior}.zip"
        caminho_zip = os.path.join(desktop, nome_zip)
        
        try:
            # Compacta a pasta
            num_arquivos = compactar_pasta(caminho_mes, caminho_zip)
            
            # Calcula o tamanho do ZIP
            tamanho_mb = os.path.getsize(caminho_zip) / (1024 * 1024)
            
            resultado = ResultadoCNPJ(
                cnpj=cnpj,
                sucesso=True,
                mensagem=f"{num_arquivos} arquivos compactados ({tamanho_mb:.2f} MB)",
                caminho_zip=caminho_zip
            )
            resultados.append(resultado)
            logger.info(f"  [{cnpj}] ✓ Backup criado: {nome_zip} ({num_arquivos} arquivos, {tamanho_mb:.2f} MB)")
        
        except PermissionError:
            resultado = ResultadoCNPJ(
                cnpj=cnpj,
                sucesso=False,
                mensagem="Sem permissão para acessar os arquivos",
                caminho_zip=None
            )
            resultados.append(resultado)
            logger.error(f"  [{cnpj}] ✗ Sem permissão de acesso")
        
        except Exception as e:
            resultado = ResultadoCNPJ(
                cnpj=cnpj,
                sucesso=False,
                mensagem=f"Erro: {str(e)}",
                caminho_zip=None
            )
            resultados.append(resultado)
            logger.error(f"  [{cnpj}] ✗ Erro: {e}")
        
        if callback_progresso:
            callback_progresso(i + 1, total)
    
    # Resumo final
    sucessos = sum(1 for r in resultados if r.sucesso)
    falhas = sum(1 for r in resultados if not r.sucesso)
    
    logger.info(f"═══ RESUMO ═══")
    logger.info(f"Total processados: {total}")
    logger.info(f"Backups criados: {sucessos}")
    logger.info(f"Ignorados/Erros: {falhas}")
    logger.info(f"═══ FIM DO BACKUP ═══\n")
    
    return resultados


# ═══════════════════════════════════════════════════════════════
# CLASSE PRINCIPAL DA INTERFACE GRÁFICA
# ═══════════════════════════════════════════════════════════════

class BackupXMLApp:
    """Aplicação principal de Backup de XML com interface Tkinter."""
    
    def __init__(self):
        """Inicializa a janela principal e todos os componentes."""
        self.janela = tk.Tk()
        self.janela.title("Backup XML - Compactador Mensal")
        self.janela.geometry("680x700")
        self.janela.minsize(580, 600)
        self.janela.configure(bg=COR_FUNDO)
        
        # Tenta definir o ícone
        self._definir_icone()
        
        # Variáveis de controle
        self.caminho_var = tk.StringVar(value=carregar_config())
        self.status_var = tk.StringVar(value="Pronto para realizar backup.")
        self.executando = False
        
        # Constrói a interface
        self._criar_interface()
        
        # Verifica o caminho inicial
        self._verificar_caminho()
        
        # Centraliza a janela na tela
        self._centralizar_janela()
    
    def _definir_icone(self):
        """Tenta definir o ícone da janela, suportando execução como script ou executável empacotado."""
        try:
            # Detecta se está rodando como executável (PyInstaller)
            if hasattr(sys, '_MEIPASS'):
                caminho_ico = os.path.join(sys._MEIPASS, "backup_xml.ico")
            else:
                caminho_ico = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backup_xml.ico")

            if os.path.exists(caminho_ico):
                self.janela.iconbitmap(caminho_ico)
        except Exception as e:
            logger.debug(f"Não foi possível carregar o ícone da janela: {e}")
    
    def _centralizar_janela(self):
        """Centraliza a janela na tela."""
        self.janela.update_idletasks()
        largura = self.janela.winfo_width()
        altura = self.janela.winfo_height()
        x = (self.janela.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.janela.winfo_screenheight() // 2) - (altura // 2)
        self.janela.geometry(f"+{x}+{y}")
    
    def _criar_interface(self):
        """Cria todos os elementos da interface gráfica."""
        
        # ─── CABEÇALHO ───
        frame_cabecalho = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_cabecalho.pack(fill="x", padx=20, pady=(20, 10))
        
        # Título principal
        tk.Label(
            frame_cabecalho,
            text="📦 Backup XML",
            font=("Segoe UI", 22, "bold"),
            fg=COR_TEXTO,
            bg=COR_FUNDO
        ).pack(anchor="w")
        
        # Subtítulo com mês de referência
        mes_anterior = obter_mes_anterior()
        nome_mes = obter_nome_mes(mes_anterior)
        tk.Label(
            frame_cabecalho,
            text=f"Compactador automático do mês anterior",
            font=("Segoe UI", 11),
            fg=COR_TEXTO_SEC,
            bg=COR_FUNDO
        ).pack(anchor="w")
        
        # Linha separadora
        tk.Frame(self.janela, bg=COR_BORDA, height=1).pack(fill="x", padx=20, pady=5)
        
        # ─── INFO DO MÊS ───
        frame_mes = tk.Frame(self.janela, bg=COR_FUNDO_CLARO, relief="flat")
        frame_mes.pack(fill="x", padx=20, pady=10)
        
        # Padding interno
        frame_mes_inner = tk.Frame(frame_mes, bg=COR_FUNDO_CLARO)
        frame_mes_inner.pack(fill="x", padx=15, pady=10)
        
        tk.Label(
            frame_mes_inner,
            text=f"📅 Mês de referência: {nome_mes}",
            font=("Segoe UI", 13, "bold"),
            fg=COR_ACENTO,
            bg=COR_FUNDO_CLARO
        ).pack(anchor="w")
        
        tk.Label(
            frame_mes_inner,
            text=f"Os backups serão salvos na Área de Trabalho",
            font=("Segoe UI", 9),
            fg=COR_TEXTO_SEC,
            bg=COR_FUNDO_CLARO
        ).pack(anchor="w", pady=(2, 0))
        
        # ─── SEÇÃO DE CAMINHO ───
        frame_caminho = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_caminho.pack(fill="x", padx=20, pady=(10, 5))
        
        tk.Label(
            frame_caminho,
            text="Pasta dos XMLs:",
            font=("Segoe UI", 10, "bold"),
            fg=COR_TEXTO,
            bg=COR_FUNDO
        ).pack(anchor="w")
        
        # Frame do campo de caminho + botão
        frame_entrada = tk.Frame(frame_caminho, bg=COR_FUNDO)
        frame_entrada.pack(fill="x", pady=(5, 0))
        
        self.entrada_caminho = tk.Entry(
            frame_entrada,
            textvariable=self.caminho_var,
            font=("Segoe UI", 10),
            bg=COR_ENTRADA,
            fg=COR_TEXTO,
            insertbackground=COR_TEXTO,
            relief="flat",
            bd=0,
            highlightthickness=2,
            highlightcolor=COR_ACENTO,
            highlightbackground=COR_BORDA
        )
        self.entrada_caminho.pack(side="left", fill="x", expand=True, ipady=8)
        
        # Botão Alterar Pasta
        self.btn_alterar = tk.Button(
            frame_entrada,
            text="📁 Alterar Pasta",
            font=("Segoe UI", 9, "bold"),
            bg=COR_BOTAO,
            fg=COR_TEXTO,
            activebackground=COR_BOTAO_HOVER,
            activeforeground=COR_TEXTO,
            relief="flat",
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self._alterar_pasta
        )
        self.btn_alterar.pack(side="right", padx=(10, 0))
        
        # Label de validação do caminho
        self.label_validacao = tk.Label(
            frame_caminho,
            text="",
            font=("Segoe UI", 9),
            fg=COR_SUCESSO,
            bg=COR_FUNDO
        )
        self.label_validacao.pack(anchor="w", pady=(3, 0))
        
        # Monitora mudanças no campo de caminho
        self.caminho_var.trace_add("write", lambda *args: self._verificar_caminho())
        
        # ─── BOTÃO PRINCIPAL ───
        frame_botao = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_botao.pack(fill="x", padx=20, pady=15)
        
        self.btn_backup = tk.Button(
            frame_botao,
            text="⬇  GERAR BACKUP DO MÊS ANTERIOR  ⬇",
            font=("Segoe UI", 14, "bold"),
            bg=COR_BOTAO_PRINCIPAL,
            fg=COR_TEXTO,
            activebackground=COR_BOTAO_PRINCIPAL_HOVER,
            activeforeground=COR_TEXTO,
            relief="flat",
            bd=0,
            pady=15,
            cursor="hand2",
            command=self._iniciar_backup
        )
        self.btn_backup.pack(fill="x", ipady=5)
        
        # Efeito hover no botão principal
        self.btn_backup.bind("<Enter>", lambda e: self.btn_backup.configure(bg=COR_BOTAO_PRINCIPAL_HOVER))
        self.btn_backup.bind("<Leave>", lambda e: self.btn_backup.configure(bg=COR_BOTAO_PRINCIPAL))
        
        # ─── BARRA DE PROGRESSO ───
        frame_progresso = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_progresso.pack(fill="x", padx=20, pady=(0, 5))
        
        # Estilo personalizado para a barra de progresso
        estilo = ttk.Style()
        estilo.theme_use('default')
        estilo.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor=COR_FUNDO_CLARO,
            background=COR_ACENTO,
            thickness=8
        )
        
        self.barra_progresso = ttk.Progressbar(
            frame_progresso,
            style="Custom.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100
        )
        self.barra_progresso.pack(fill="x")
        
        self.label_progresso = tk.Label(
            frame_progresso,
            text="",
            font=("Segoe UI", 9),
            fg=COR_TEXTO_SEC,
            bg=COR_FUNDO
        )
        self.label_progresso.pack(anchor="e", pady=(2, 0))
        
        # ─── STATUS ───
        frame_status = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_status.pack(fill="x", padx=20, pady=(5, 0))
        
        tk.Label(
            frame_status,
            text="Status:",
            font=("Segoe UI", 10, "bold"),
            fg=COR_TEXTO,
            bg=COR_FUNDO
        ).pack(anchor="w")
        
        self.label_status = tk.Label(
            frame_status,
            textvariable=self.status_var,
            font=("Segoe UI", 10),
            fg=COR_SUCESSO,
            bg=COR_FUNDO,
            wraplength=600,
            justify="left"
        )
        self.label_status.pack(anchor="w", pady=(2, 0))
        
        # ─── ÁREA DE RESULTADOS ───
        frame_resultado = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_resultado.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        tk.Label(
            frame_resultado,
            text="Resultados:",
            font=("Segoe UI", 10, "bold"),
            fg=COR_TEXTO,
            bg=COR_FUNDO
        ).pack(anchor="w")
        
        # Área de texto com scroll para resultados
        frame_texto = tk.Frame(frame_resultado, bg=COR_BORDA, bd=1, relief="flat")
        frame_texto.pack(fill="both", expand=True, pady=(5, 0))
        
        self.texto_resultado = tk.Text(
            frame_texto,
            font=("Consolas", 9),
            bg=COR_FUNDO_CLARO,
            fg=COR_TEXTO,
            relief="flat",
            bd=0,
            wrap="word",
            state="disabled",
            padx=10,
            pady=10,
            insertbackground=COR_TEXTO,
            selectbackground=COR_PRIMARIA
        )
        
        scrollbar = tk.Scrollbar(
            frame_texto,
            orient="vertical",
            command=self.texto_resultado.yview,
            bg=COR_FUNDO_CLARO,
            troughcolor=COR_FUNDO_CLARO
        )
        self.texto_resultado.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        self.texto_resultado.pack(fill="both", expand=True)
        
        # ─── RODAPÉ ───
        frame_rodape = tk.Frame(self.janela, bg=COR_FUNDO)
        frame_rodape.pack(fill="x", padx=20, pady=(0, 10))
        
        tk.Label(
            frame_rodape,
            text="Backup XML v1.0 | Compactador Mensal Automático",
            font=("Segoe UI", 8),
            fg=COR_TEXTO_SEC,
            bg=COR_FUNDO
        ).pack(side="left")
        
        # Botão para abrir o log
        btn_log = tk.Button(
            frame_rodape,
            text="📄 Ver Log",
            font=("Segoe UI", 8),
            bg=COR_FUNDO,
            fg=COR_TEXTO_SEC,
            activebackground=COR_FUNDO_CLARO,
            activeforeground=COR_TEXTO,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._abrir_log
        )
        btn_log.pack(side="right")
    
    # ─── MÉTODOS DE INTERFACE ───
    
    def _verificar_caminho(self):
        """Verifica se o caminho informado existe e atualiza a interface."""
        caminho = self.caminho_var.get().strip()
        
        if not caminho:
            self.label_validacao.configure(text="⚠ Informe o caminho da pasta.", fg=COR_ALERTA)
            self.btn_backup.configure(state="disabled", bg="#555555", cursor="arrow")
            return
        
        if os.path.exists(caminho) and os.path.isdir(caminho):
            # Conta quantas subpastas existem
            try:
                subpastas = [d for d in os.listdir(caminho) if os.path.isdir(os.path.join(caminho, d))]
                self.label_validacao.configure(
                    text=f"✓ Pasta válida — {len(subpastas)} subpasta(s) encontrada(s)",
                    fg=COR_SUCESSO
                )
                self.btn_backup.configure(state="normal", bg=COR_BOTAO_PRINCIPAL, cursor="hand2")
            except PermissionError:
                self.label_validacao.configure(text="✗ Sem permissão para acessar esta pasta.", fg=COR_ERRO)
                self.btn_backup.configure(state="disabled", bg="#555555", cursor="arrow")
        else:
            self.label_validacao.configure(text="✗ Caminho não encontrado.", fg=COR_ERRO)
            self.btn_backup.configure(state="disabled", bg="#555555", cursor="arrow")
    
    def _alterar_pasta(self):
        """Abre o diálogo de seleção de pasta."""
        caminho_atual = self.caminho_var.get().strip()
        inicio = caminho_atual if os.path.exists(caminho_atual) else "C:\\"
        
        nova_pasta = filedialog.askdirectory(
            title="Selecione a pasta principal com as pastas de CNPJ",
            initialdir=inicio
        )
        
        if nova_pasta:
            self.caminho_var.set(nova_pasta)
            salvar_config(nova_pasta)
    
    def _atualizar_status(self, mensagem, cor=None):
        """Atualiza a mensagem de status na interface."""
        self.status_var.set(mensagem)
        if cor:
            self.label_status.configure(fg=cor)
    
    def _atualizar_progresso(self, valor, maximo):
        """Atualiza a barra de progresso."""
        if maximo > 0:
            percentual = (valor / maximo) * 100
            self.barra_progresso["value"] = percentual
            self.label_progresso.configure(text=f"{valor}/{maximo} ({percentual:.0f}%)")
        else:
            self.barra_progresso["value"] = 0
            self.label_progresso.configure(text="")
    
    def _adicionar_resultado(self, texto, tag=None):
        """Adiciona texto na área de resultados."""
        self.texto_resultado.configure(state="normal")
        if tag:
            self.texto_resultado.insert("end", texto + "\n", tag)
        else:
            self.texto_resultado.insert("end", texto + "\n")
        self.texto_resultado.see("end")
        self.texto_resultado.configure(state="disabled")
    
    def _limpar_resultados(self):
        """Limpa a área de resultados."""
        self.texto_resultado.configure(state="normal")
        self.texto_resultado.delete("1.0", "end")
        self.texto_resultado.configure(state="disabled")
    
    def _abrir_log(self):
        """Abre o arquivo de log no editor padrão."""
        if os.path.exists(ARQUIVO_LOG):
            os.startfile(ARQUIVO_LOG)
        else:
            messagebox.showinfo("Log", "Arquivo de log ainda não foi criado.\nEle será criado após o primeiro backup.")
    
    # ─── LÓGICA DE BACKUP ───
    
    def _iniciar_backup(self):
        """Inicia o processo de backup em uma thread separada."""
        if self.executando:
            return
        
        caminho = self.caminho_var.get().strip()
        
        if not caminho or not os.path.exists(caminho):
            messagebox.showerror(
                "Erro",
                "O caminho informado não existe.\nPor favor, selecione uma pasta válida."
            )
            return
        
        # Salva o caminho usado
        salvar_config(caminho)
        
        # Prepara a interface para execução
        self.executando = True
        self.btn_backup.configure(state="disabled", bg="#555555", cursor="arrow")
        self.btn_alterar.configure(state="disabled")
        self.entrada_caminho.configure(state="disabled")
        self._limpar_resultados()
        self.barra_progresso["value"] = 0
        
        # Configura tags de cor na área de texto
        self.texto_resultado.tag_configure("sucesso", foreground=COR_SUCESSO)
        self.texto_resultado.tag_configure("erro", foreground=COR_ERRO)
        self.texto_resultado.tag_configure("alerta", foreground=COR_ALERTA)
        self.texto_resultado.tag_configure("info", foreground=COR_TEXTO_SEC)
        self.texto_resultado.tag_configure("titulo", foreground=COR_ACENTO, font=("Consolas", 10, "bold"))
        
        # Inicia em thread separada para não travar a interface
        thread = threading.Thread(
            target=self._executar_backup_thread,
            args=(caminho,),
            daemon=True
        )
        thread.start()
    
    def _executar_backup_thread(self, caminho):
        """Executa o backup em uma thread separada."""
        mes_anterior = obter_mes_anterior()
        nome_mes = obter_nome_mes(mes_anterior)
        
        # Callbacks que atualizam a interface de forma segura
        def cb_progresso(valor, maximo):
            self.janela.after(0, self._atualizar_progresso, valor, maximo)
        
        def cb_status(mensagem):
            self.janela.after(0, self._atualizar_status, mensagem, COR_ALERTA)
        
        # Adiciona cabeçalho
        self.janela.after(0, self._adicionar_resultado,
                         f"═══ BACKUP XML — {nome_mes} ═══", "titulo")
        self.janela.after(0, self._adicionar_resultado,
                         f"Pasta: {caminho}", "info")
        self.janela.after(0, self._adicionar_resultado,
                         f"Destino: {obter_desktop()}", "info")
        self.janela.after(0, self._adicionar_resultado, "")
        
        try:
            # Executa o backup
            resultados = executar_backup(caminho, cb_progresso, cb_status)
            
            # Processa resultados
            self.janela.after(0, self._exibir_resultados, resultados, nome_mes)
        
        except Exception as e:
            logger.error(f"Erro crítico durante backup: {e}")
            self.janela.after(0, self._atualizar_status, f"Erro ao acessar diretório: {e}", COR_ERRO)
            self.janela.after(0, self._adicionar_resultado, f"✗ ERRO: {e}", "erro")
        
        finally:
            # Reabilita a interface
            self.janela.after(0, self._finalizar_interface)
    
    def _exibir_resultados(self, resultados, nome_mes):
        """Exibe os resultados na área de texto."""
        if not resultados:
            self._adicionar_resultado("Nenhuma pasta válida encontrada.", "alerta")
            self._atualizar_status("Nenhuma pasta válida encontrada.", COR_ALERTA)
            return
        
        sucessos = [r for r in resultados if r.sucesso]
        falhas = [r for r in resultados if not r.sucesso]
        
        # Exibe sucessos
        if sucessos:
            self._adicionar_resultado(f"✓ BACKUPS CRIADOS ({len(sucessos)}):", "sucesso")
            for r in sucessos:
                self._adicionar_resultado(f"  ✓ {r.cnpj} — {r.mensagem}", "sucesso")
            self._adicionar_resultado("")
        
        # Exibe falhas/ignorados
        if falhas:
            self._adicionar_resultado(f"⚠ IGNORADOS ({len(falhas)}):", "alerta")
            for r in falhas:
                self._adicionar_resultado(f"  — {r.cnpj}: {r.mensagem}", "alerta")
            self._adicionar_resultado("")
        
        # Resumo final
        self._adicionar_resultado("═══ RESUMO ═══", "titulo")
        self._adicionar_resultado(f"  Total processados: {len(resultados)}", "info")
        self._adicionar_resultado(f"  Backups criados:   {len(sucessos)}", "sucesso")
        self._adicionar_resultado(f"  Ignorados:         {len(falhas)}", "alerta")
        self._adicionar_resultado(f"  Salvos em:         {obter_desktop()}", "info")
        
        # Mensagem de status final
        if sucessos:
            self._atualizar_status(
                f"Backup concluído com sucesso! {len(sucessos)} arquivo(s) gerado(s) na Área de Trabalho.",
                COR_SUCESSO
            )
        else:
            self._atualizar_status(
                "Nenhuma pasta válida encontrada para o mês anterior.",
                COR_ALERTA
            )
    
    def _finalizar_interface(self):
        """Reabilita os controles da interface após a execução."""
        self.executando = False
        self.entrada_caminho.configure(state="normal")
        self.btn_alterar.configure(state="normal")
        self._verificar_caminho()  # Re-verifica para reabilitar o botão se necessário
    
    # ─── EXECUÇÃO ───
    
    def executar(self):
        """Inicia o loop principal da aplicação."""
        logger.info("Aplicação iniciada")
        self.janela.mainloop()
        logger.info("Aplicação encerrada")


# ═══════════════════════════════════════════════════════════════
# PONTO DE ENTRADA
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = BackupXMLApp()
    app.executar()
