from helpers import listar_arquivos
from local_process import processar_relatorio

if __name__ == "__main__":
    lista_relatorios = listar_arquivos("relatorios/")

    for relatorio in lista_relatorios:
        processar_relatorio(f"relatorios/{relatorio}")