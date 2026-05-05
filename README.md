# 📦 Backup XML - Compactador Mensal Automático

Programa desktop simples para Windows que compacta automaticamente as pastas de XML do mês anterior, organizadas por CNPJ, e salva os arquivos `.zip` na Área de Trabalho.

---

## ✨ Funcionalidades

- 🔍 Detecta automaticamente o mês anterior
- 📂 Percorre todas as pastas de CNPJ
- 🗜️ Compacta cada pasta mensal em `.zip`
- 💾 Salva na Área de Trabalho automaticamente
- 📊 Barra de progresso em tempo real
- 📝 Log detalhado em arquivo `.txt`
- 💡 Salva a última pasta usada
- 🎨 Interface moderna e minimalista

## 📁 Estrutura Esperada

```
C:\Consysa\DFe\
├── 12345678000199\
│   ├── 202601\
│   ├── 202602\
│   └── 202603\
├── 98765432000188\
│   ├── 202601\
│   └── 202602\
```

## 🚀 Como Usar

### Executando com Python
```bash
python backup_xml.py
```

### Gerando o .exe
```bash
# Opção 1: Usar o script automático
build.bat

# Opção 2: Manualmente
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name "Backup XML" --icon "backup_xml.ico" backup_xml.py
```

O executável será gerado em `dist/Backup XML.exe`.

## 📦 Resultado

Para cada CNPJ com pasta do mês anterior, gera:
```
Backup_XML_<CNPJ>_<AAAAMM>.zip
```

Exemplo: `Backup_XML_12345678000199_202604.zip`

## 🛠️ Requisitos

- **Python** 3.7+
- **Tkinter** (incluso no Python)
- **Pillow** (apenas para gerar o ícone)
- **PyInstaller** (apenas para gerar o .exe)

## 📝 Licença

Uso livre.
