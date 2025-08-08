import os
import re
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from PyPDF2 import PdfReader

# Regex e palavras inválidas
regex_recebemos = re.compile(r'RECEBEMOS DE\s+([A-ZÇÃÕÉÊÁÍÓÚÜ0-9\s\.\-&]+)', re.IGNORECASE)
palavras_invalidas = [
    "BAIRRO", "DISTRITO", "FATURA", "DUPLICATA", "ENDEREÇO", "DESTINATÁRIO",
    "REMETENTE", "INSCRIÇÃO", "CEP", "CNPJ", "MUNICÍPIO", "UF", "DATA"
]

def nome_valido(nome):
    nome_maiusculo = nome.upper()
    return (
        len(nome_maiusculo.strip()) >= 5 and
        not any(palavra in nome_maiusculo for palavra in palavras_invalidas)
    )

def gerar_nome_com_sufixo(base_path, nome_base):
    contador = 1
    nome_final = f"{nome_base}.pdf"
    while os.path.exists(os.path.join(base_path, nome_final)):
        nome_final = f"{nome_base} ({contador}).pdf"
        contador += 1
    return nome_final

def processar_pasta(pasta):
    subpasta_nao_identificados = os.path.join(pasta, "nao_identificados")
    os.makedirs(subpasta_nao_identificados, exist_ok=True)

    arquivos_pdf = [f for f in os.listdir(pasta) if f.lower().endswith('.pdf')]
    total = len(arquivos_pdf)
    renomeados = 0
    movidos = 0

    if total == 0:
        messagebox.showinfo("Aviso", "Nenhum arquivo PDF encontrado na pasta.")
        return

    progresso["maximum"] = total

    for i, nome_arquivo in enumerate(arquivos_pdf, start=1):
        caminho_arquivo = os.path.join(pasta, nome_arquivo)

        try:
            leitor = PdfReader(caminho_arquivo)
            texto = ''
            for pagina in leitor.pages:
                texto += pagina.extract_text() or ''

            linhas = texto.splitlines()
            nome_empresa = None

            for linha in linhas[:15]:
                match = regex_recebemos.search(linha)
                if match:
                    nome = match.group(1).strip()
                    nome = nome.split(" OS")[0].strip()
                    if nome_valido(nome):
                        nome_empresa = nome
                        break

            if nome_empresa:
                nome_limpo = re.sub(r'[\\/*?:"<>|]', '', nome_empresa)
                novo_nome = gerar_nome_com_sufixo(pasta, nome_limpo)
                novo_caminho = os.path.join(pasta, novo_nome)
                os.rename(caminho_arquivo, novo_caminho)
                renomeados += 1
            else:
                destino = os.path.join(subpasta_nao_identificados, nome_arquivo)
                shutil.move(caminho_arquivo, destino)
                movidos += 1

        except Exception as e:
            destino = os.path.join(subpasta_nao_identificados, nome_arquivo)
            shutil.move(caminho_arquivo, destino)
            movidos += 1

        # Atualiza barra de progresso e texto de status
        progresso["value"] = i
        percentual = int((i / total) * 100)
        texto_progresso.set(f"{percentual}%")
        janela.update_idletasks()

    messagebox.showinfo("Finalizado", f"Total: {total}\nRenomeados: {renomeados}\nNão identificados: {movidos}")
    progresso["value"] = 0
    texto_progresso.set("")

# GUI
def selecionar_pasta():
    pasta = filedialog.askdirectory()
    if pasta:
        processar_pasta(pasta)

# === INTERFACE ===
janela = tk.Tk()
janela.title("Renomeador de PDFs - Fornecedores")
janela.geometry("420x250")
janela.resizable(False, False)

label = tk.Label(janela, text="Clique para selecionar a pasta com PDFs", font=("Arial", 12))
label.pack(pady=20)

botao = tk.Button(janela, text="Selecionar Pasta", font=("Arial", 12), command=selecionar_pasta)
botao.pack(pady=10)

# Barra de progresso
progresso = ttk.Progressbar(janela, length=300, mode='determinate')
progresso.pack(pady=10)

# Porcentagem
texto_progresso = tk.StringVar()
label_porcentagem = tk.Label(janela, textvariable=texto_progresso, font=("Arial", 11))
label_porcentagem.pack()

janela.mainloop()
