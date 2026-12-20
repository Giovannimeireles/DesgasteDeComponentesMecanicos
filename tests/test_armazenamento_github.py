"""Testa o RepositorioGitHub com uma API falsa (sem rede)."""

import base64
import json

from desgaste.armazenamento import RepositorioGitHub, adicionar_ativo


class Resp:
    def __init__(self, status, corpo=None):
        self.status_code, self._corpo = status, corpo or {}
        self.text = json.dumps(self._corpo)

    def json(self):
        return self._corpo


class GitHubFalso:
    """Guarda um arquivo e simula conflito de sha na primeira gravação."""

    def __init__(self):
        self.conteudo, self.sha, self.conflitos = None, None, 1
        self.headers = {}

    def get(self, url, params=None, timeout=None):
        if self.conteudo is None:
            return Resp(404)
        return Resp(200, {"content": base64.b64encode(self.conteudo).decode(), "sha": self.sha})

    def put(self, url, json=None, timeout=None):
        if self.conflitos:
            self.conflitos -= 1
            return Resp(409, {"message": "sha does not match"})
        if self.sha and json.get("sha") != self.sha:
            return Resp(409, {"message": "sha mismatch"})
        self.conteudo = base64.b64decode(json["content"])
        self.sha = f"sha{len(self.conteudo)}"
        return Resp(201, {})


def test_github_cria_e_atualiza_com_retentativa():
    repo = RepositorioGitHub("token", "usuario/dados")
    repo.sessao = GitHubFalso()
    repo.atualizar(lambda d: adicionar_ativo(d, {"tag": "A"}), "cria A")  # 1º PUT dá conflito e repete
    repo.atualizar(lambda d: adicionar_ativo(d, {"tag": "B"}), "cria B")
    dados, sha = repo.ler()
    assert [a["tag"] for a in dados["ativos"]] == ["A", "B"] and sha
