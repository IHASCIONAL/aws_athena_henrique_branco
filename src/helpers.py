import os

def listar_arquivos(pasta):
    return [f for f in os.listdir(pasta) if os.path.isfile(os.path.join(pasta, f))]