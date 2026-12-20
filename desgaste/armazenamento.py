"""Onde os dados ficam salvos.

Dois "repositórios" com a mesma interface:

- ``RepositorioLocal``  : um arquivo JSON no disco (uso no seu computador).
- ``RepositorioGitHub`` : um arquivo JSON dentro de um repositório GitHub (de preferência
  privado). Cada alteração vira um commit — histórico completo e gratuito, e os dados
  sobrevivem aos reinícios do Streamlit Community Cloud.

Formato do banco (``banco_desgaste.json``)::

    {"versao": 1, "ativos": [...], "medicoes": [...]}
"""

from __future__ import annotations

import base64
import json
import os
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Callable

import requests

VERSAO_BANCO = 1


def banco_vazio() -> dict:
    return {"versao": VERSAO_BANCO, "ativos": [], "medicoes": []}


def novo_id() -> str:
    return uuid.uuid4().hex[:10]


def agora_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def normalizar(dados: dict) -> dict:
    base = banco_vazio()
    base.update(dados or {})
    base.setdefault("ativos", [])
    base.setdefault("medicoes", [])
    return base


class ConflitoDeVersao(Exception):
    """Outra pessoa salvou ao mesmo tempo; a operação será repetida com os dados novos."""


class ErroArmazenamento(Exception):
    pass


class RepositorioBase:
    descricao = "base"
    persistente = False

    def ler(self) -> tuple[dict, str | None]:
        raise NotImplementedError

    def escrever(self, dados: dict, versao: str | None, mensagem: str) -> None:
        raise NotImplementedError

    def atualizar(self, operacao: Callable[[dict], None], mensagem: str, tentativas: int = 4) -> dict:
        """Lê a versão mais recente, aplica ``operacao`` e salva. Repete em caso de conflito."""
        for _ in range(tentativas):
            dados, versao = self.ler()
            operacao(dados)
            try:
                self.escrever(dados, versao, mensagem)
                return dados
            except ConflitoDeVersao:
                continue
        raise ErroArmazenamento("Não foi possível salvar: muitas alterações simultâneas. Tente novamente.")


class RepositorioLocal(RepositorioBase):
    persistente = True

    def __init__(self, caminho: str | Path):
        self.caminho = Path(caminho)
        self.descricao = f"Arquivo local ({self.caminho})"

    def ler(self):
        if not self.caminho.exists():
            return banco_vazio(), None
        with self.caminho.open(encoding="utf-8") as fh:
            return normalizar(json.load(fh)), None

    def escrever(self, dados, versao, mensagem):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.caminho.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(dados, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.caminho)  # gravação atômica: nunca deixa o arquivo pela metade


class RepositorioGitHub(RepositorioBase):
    persistente = True
    API = "https://api.github.com"

    def __init__(self, token: str, repositorio: str, branch: str = "main", arquivo: str = "banco_desgaste.json"):
        self.repositorio, self.branch, self.arquivo = repositorio, branch, arquivo
        self.descricao = f"GitHub ({repositorio} › {branch} › {arquivo})"
        self.sessao = requests.Session()
        self.sessao.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        })

    @property
    def _url(self) -> str:
        return f"{self.API}/repos/{self.repositorio}/contents/{self.arquivo}"

    def ler(self):
        r = self.sessao.get(self._url, params={"ref": self.branch}, timeout=20)
        if r.status_code == 404:
            return banco_vazio(), None
        if r.status_code != 200:
            raise ErroArmazenamento(f"GitHub respondeu {r.status_code} ao ler os dados: {r.text[:200]}")
        corpo = r.json()
        if corpo.get("content"):
            conteudo = base64.b64decode(corpo["content"]).decode("utf-8")
        else:  # arquivos > 1 MB vêm sem conteúdo inline
            raw = self.sessao.get(corpo["download_url"], timeout=30)
            raw.raise_for_status()
            conteudo = raw.text
        return normalizar(json.loads(conteudo)), corpo["sha"]

    def escrever(self, dados, versao, mensagem):
        conteudo = json.dumps(dados, ensure_ascii=False, indent=2).encode("utf-8")
        corpo = {"message": mensagem, "content": base64.b64encode(conteudo).decode(), "branch": self.branch}
        if versao:
            corpo["sha"] = versao
        r = self.sessao.put(self._url, json=corpo, timeout=30)
        if r.status_code in (409, 422) and "sha" in r.text.lower():
            raise ConflitoDeVersao()
        if r.status_code == 409:
            raise ConflitoDeVersao()
        if r.status_code not in (200, 201):
            raise ErroArmazenamento(f"GitHub respondeu {r.status_code} ao salvar: {r.text[:200]}")


def criar_repositorio(config: dict | None) -> RepositorioBase:
    """Cria o repositório a partir da seção ``[armazenamento]`` dos secrets (ou do padrão local)."""
    config = dict(config or {})
    if config.get("tipo") == "github" and config.get("token") and config.get("repositorio"):
        return RepositorioGitHub(
            token=config["token"],
            repositorio=config["repositorio"],
            branch=config.get("branch", "main"),
            arquivo=config.get("arquivo", "banco_desgaste.json"),
        )
    caminho = config.get("arquivo_local") or os.environ.get("DESGASTE_ARQUIVO", "dados/banco_desgaste.json")
    return RepositorioLocal(caminho)


# ----------------------------------------------------------------------------- operações
def adicionar_ativo(dados: dict, ativo: dict) -> dict:
    ativo = {**ativo, "id": ativo.get("id") or novo_id(), "criado_em": ativo.get("criado_em") or agora_iso()}
    dados["ativos"].append(ativo)
    return ativo


def atualizar_ativo(dados: dict, ativo_id: str, campos: dict) -> None:
    for a in dados["ativos"]:
        if a["id"] == ativo_id:
            a.update(campos)
            a["atualizado_em"] = agora_iso()


def excluir_ativo(dados: dict, ativo_id: str) -> None:
    dados["ativos"] = [a for a in dados["ativos"] if a["id"] != ativo_id]
    dados["medicoes"] = [m for m in dados["medicoes"] if m["ativo_id"] != ativo_id]


def adicionar_medicao(dados: dict, medicao: dict) -> dict:
    medicao = {**medicao, "id": medicao.get("id") or novo_id(), "criado_em": medicao.get("criado_em") or agora_iso()}
    dados["medicoes"].append(medicao)
    return medicao


def atualizar_medicao(dados: dict, medicao_id: str, campos: dict) -> None:
    for m in dados["medicoes"]:
        if m["id"] == medicao_id:
            m.update(campos)
            m["atualizado_em"] = agora_iso()


def excluir_medicao(dados: dict, medicao_id: str) -> None:
    dados["medicoes"] = [m for m in dados["medicoes"] if m["id"] != medicao_id]


def mesclar(dados: dict, novos: dict) -> tuple[int, int]:
    """Acrescenta ativos/medições de ``novos`` que ainda não existem (pelo id)."""
    ids_a = {a["id"] for a in dados["ativos"]}
    ids_m = {m["id"] for m in dados["medicoes"]}
    na = [a for a in novos.get("ativos", []) if a.get("id") not in ids_a]
    nm = [m for m in novos.get("medicoes", []) if m.get("id") not in ids_m]
    dados["ativos"].extend(na)
    dados["medicoes"].extend(nm)
    return len(na), len(nm)
