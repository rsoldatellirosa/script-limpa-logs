# Script Limpa Logs
#script para conectar em vários servidores e deletar alguns arquivos.


# cleanup_servidores.py

Documentação técnica — Limpeza automatizada de logs via SFTP  
**Hapolo Soluções Digitais**

---

## Visão geral

Este script realiza a limpeza automatizada de arquivos de log em múltiplos servidores Linux via protocolo SFTP. Ele foi desenvolvido para substituir o processo manual de acesso a cada servidor e exclusão individual de arquivos, consolidando toda a operação em uma única execução a partir de uma máquina Windows.

| Campo | Valor |
|---|---|
| Linguagem | Python 3.x |
| Protocolo | SFTP (SSH) |
| Porta padrão |  |
| Usuário padrão |  |
| Servidores |  |
| Arquivo de log | `cleanup_YYYYMMDD_HHMMSS.log` (gerado a cada execução) |

---

## Pré-requisitos

### 1. Python 3.x

Baixe e instale em: https://python.org/downloads

Durante a instalação, marque a opção **Add Python to PATH**.

Verifique a instalação:
```bash
python --version
```

### 2. Biblioteca paramiko

**Windows (Prompt de Comando):**
```bash
pip install paramiko
```

**WSL (Ubuntu no Windows):**
```bash
pip3 install paramiko --break-system-packages
```

---

## Como executar

### Opção 1 — Terminal / Prompt de Comando
```bash
cd /caminho/para/a/pasta
python3 cleanup_servidores.py
```

### Opção 2 — Duplo clique (Windows)

Crie um arquivo `rodar.bat` na mesma pasta do script com o conteúdo:
```bat
@echo off
python cleanup_servidores.py
pause
```
Basta dar dois cliques no arquivo para executar.

### Agendamento automático (opcional)

Utilize o **Agendador de Tarefas do Windows** (Task Scheduler) apontando para o `rodar.bat` para executar automaticamente em horários fixos.

---

## Comportamento do script

O script percorre todos os servidores configurados em sequência. Para cada servidor:

- **Conecta via SFTP** na porta X com o usuário Y
- **Pastas padrão (`PASTAS_ALVO`):** apaga apenas os arquivos diretos, sem entrar em subpastas
- **Pasta `PASTA ALVO` (`PASTAS_RECURSIVAS`):** entra em cada subpasta (nomes UUID/aleatórios), apaga os arquivos dentro e preserva as subpastas
- **Gera log detalhado** de cada arquivo deletado ou erro encontrado
- **Exibe resumo no terminal** ao final de cada servidor e ao final geral

### Tipos de limpeza

| Tipo | Apaga arquivos | Preserva subpastas |
|---|---|---|
| `PASTAS_ALVO` | Somente diretos | ✅ Sim |
| `PASTAS_RECURSIVAS` | Diretos + dentro de subpastas | ✅ Sim |

---

## Pastas monitoradas

### PASTAS_ALVO — limpeza direta

Arquivos soltos dentro destas pastas são deletados. Subpastas são ignoradas.

```
  XXXX
```

### PASTAS_RECURSIVAS — limpeza com subpastas

Arquivos dentro da pasta e dentro de suas subpastas são deletados. As subpastas em si são mantidas.

```
 XXXX
```

> As subpastas de `/XX/XXXX/l` possuem nomes de hash (UUID) gerados automaticamente pelo sistema. O script as detecta dinamicamente, sem necessidade de conhecer os nomes previamente.

---

## Servidores configurados

Total: **35 servidores**. Todos utilizam porta `YY` e usuário `XXXXXX`.

| Nome |
|---|
| |

---

## Como adicionar um novo servidor

Abra o arquivo `cleanup_servidores.py` e localize a variável `SERVIDORES`. Adicione um novo bloco seguindo o padrão:

```python
{"nome": "NOVO", "host": "000.000.000.000", "password": "senha"},
```

Se o servidor usar uma porta diferente da padrão ():
```python
{"nome": "NOVO", "host": "000.000.000.000", "password": "senha", "port": 22},
```

Se o servidor usar um usuário diferente :
```python
{"nome": "NOVO", "host": "000.000.000.000", "password": "senha", "user": "admin"},
```

---

## Como adicionar ou remover uma pasta

**Pasta simples** (apenas arquivos diretos) → edite a lista `PASTAS_ALVO`

**Pasta com subpastas** (limpeza recursiva) → edite a lista `PASTAS_RECURSIVAS`

Ambas as listas ficam no início do arquivo, logo após as configurações de porta e usuário.

---

## Arquivo de log

A cada execução, um arquivo `.log` é gerado automaticamente na mesma pasta do script:

```
cleanup_YYYYMMDD_HHMMSS.log
```

Exemplo: `cleanup_20260313_143000.log`

O log registra:
- Cada arquivo deletado com seu caminho completo
- Avisos de pastas não encontradas ou sem permissão
- Erros de conexão por servidor
- Totais por servidor ao final de cada bloco

---

## Aviso de segurança

As credenciais dos servidores estão armazenadas diretamente no arquivo `.py`. Recomendações:

- Mantenha o arquivo em local seguro, **fora de repositórios Git** públicos ou privados compartilhados
- Não envie o arquivo por e-mail ou serviços de armazenamento em nuvem sem criptografia
- Para ambientes com maior exigência de segurança, considere migrar as senhas para variáveis de ambiente ou um arquivo `.env` separado
