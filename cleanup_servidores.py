import paramiko
import logging
import stat
from datetime import datetime

# ─── Configuração dos servidores ────────────────────────────
PORTA_PADRAO   = X
USUARIO_PADRAO = "X"

# Pastas limpas normalmente (apenas arquivos diretos)
PASTAS_ALVO = [
    "",
]

# Pastas onde arquivos diretos E arquivos dentro de subpastas são apagados
# As subpastas em si são preservadas
PASTAS_RECURSIVAS = [
    "/var/log/journal",
]

SERVIDORES = [
    {"X"},
]

# ─── Logging ────────────────────────────────────────────────
LOG_FILE = f"cleanup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s"
)
log = logging.getLogger()

# ─── Funções ────────────────────────────────────────────────
def limpar_pasta(sftp: paramiko.SFTPClient, pasta: str) -> int:
    """Apaga apenas os arquivos diretos dentro da pasta (não entra em subpastas)."""
    try:
        itens = sftp.listdir_attr(pasta)
    except FileNotFoundError:
        log.warning(f"  Pasta não encontrada: {pasta}")
        return 0
    except Exception as e:
        log.warning(f"  Erro ao acessar {pasta}: {e}")
        return 0

    deletados = 0
    for item in itens:
        if stat.S_ISREG(item.st_mode):
            caminho = f"{pasta}/{item.filename}"
            try:
                sftp.remove(caminho)
                log.info(f"  Deletado: {caminho}")
                deletados += 1
            except Exception as e:
                log.error(f"  Erro ao deletar {caminho}: {e}")

    return deletados


def limpar_pasta_recursiva(sftp: paramiko.SFTPClient, pasta: str) -> int:
    """Apaga arquivos diretos e arquivos dentro de subpastas.
    As subpastas em si são preservadas."""
    try:
        itens = sftp.listdir_attr(pasta)
    except FileNotFoundError:
        log.warning(f"  Pasta não encontrada: {pasta}")
        return 0
    except Exception as e:
        log.warning(f"  Erro ao acessar {pasta}: {e}")
        return 0

    deletados = 0
    for item in itens:
        caminho = f"{pasta}/{item.filename}"

        if stat.S_ISREG(item.st_mode):
            # Arquivo direto na pasta raiz
            try:
                sftp.remove(caminho)
                log.info(f"  Deletado: {caminho}")
                deletados += 1
            except Exception as e:
                log.error(f"  Erro ao deletar {caminho}: {e}")

        elif stat.S_ISDIR(item.st_mode):
            # Subpasta (qualquer nome) — apaga apenas o conteúdo, preserva a pasta
            try:
                sub_itens = sftp.listdir_attr(caminho)
                for sub in sub_itens:
                    if stat.S_ISREG(sub.st_mode):
                        sub_caminho = f"{caminho}/{sub.filename}"
                        try:
                            sftp.remove(sub_caminho)
                            log.info(f"  Deletado: {sub_caminho}")
                            deletados += 1
                        except Exception as e:
                            log.error(f"  Erro ao deletar {sub_caminho}: {e}")
                log.info(f"  Subpasta preservada: {caminho}")
            except Exception as e:
                log.error(f"  Erro ao acessar subpasta {caminho}: {e}")

    return deletados


def processar_servidor(servidor: dict) -> dict:
    nome  = servidor["nome"]
    host  = servidor["host"]
    senha = servidor["password"]
    port  = servidor.get("port", PORTA_PADRAO)
    user  = servidor.get("user", USUARIO_PADRAO)

    resultado = {"nome": nome, "host": host, "sucesso": False,
                 "total_deletados": 0, "erros": []}

    print(f"\n{'─'*55}")
    print(f"  {nome:<12}  {host}:{port}")
    print(f"{'─'*55}")
    log.info(f"=== Iniciando: {nome} ({host}:{port}) ===")

    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.WarningPolicy())
        ssh.connect(host, port=port, username=user, password=senha, timeout=30)
        log.info(f"Conectado: {host}:{port}")

        sftp = ssh.open_sftp()

        for pasta in PASTAS_ALVO:
            deletados = limpar_pasta(sftp, pasta)
            resultado["total_deletados"] += deletados
            print(f"  ✓  {pasta:<45}  {deletados} arquivo(s)")

        for pasta in PASTAS_RECURSIVAS:
            deletados = limpar_pasta_recursiva(sftp, pasta)
            resultado["total_deletados"] += deletados
            print(f"  ✓  {pasta:<45}  {deletados} arquivo(s) (subpastas preservadas)")

        sftp.close()
        ssh.close()

        resultado["sucesso"] = True
        log.info(f"=== Concluído: {nome} — {resultado['total_deletados']} arquivo(s) ===")

    except Exception as e:
        msg = f"Falha na conexão com {host}:{port}: {e}"
        resultado["erros"].append(msg)
        log.error(msg)
        print(f"  ✗  Erro: {e}")

    return resultado


def imprimir_resumo(resultados: list[dict]):
    print(f"\n{'═'*55}")
    print("  RESUMO FINAL")
    print(f"{'═'*55}")
    total_geral = 0
    com_erro    = 0
    for r in resultados:
        status = "✓" if r["sucesso"] else "✗"
        if not r["sucesso"]:
            com_erro += 1
        print(f"  {status}  {r['nome']:<15}  {r['total_deletados']} arquivo(s) deletado(s)")
        total_geral += r["total_deletados"]
    print(f"{'─'*55}")
    print(f"     {'Total geral':<15}  {total_geral} arquivo(s)")
    print(f"     Servidores OK: {len(resultados) - com_erro}/{len(resultados)}")
    print(f"\n  Log salvo em: {LOG_FILE}\n")


# ─── Main ───────────────────────────────────────────────────
def main():
    print(f"\nIniciando limpeza em {len(SERVIDORES)} servidores...")
    resultados = [processar_servidor(s) for s in SERVIDORES]
    imprimir_resumo(resultados)


if __name__ == "__main__":
    main()
