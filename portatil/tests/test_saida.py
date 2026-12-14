"""Saída das skills portáteis: a versionada em `portatil/<ambiente>/` está em dia com a fonte, só cita skills portadas
e nem ela nem os adaptadores trazem algo de um vault específico."""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
PORTATIL = os.path.join(RAIZ, "portatil")
sys.path.insert(0, os.path.join(RAIZ, "plugins", "butler", "skills", "gerente", "tests"))
sys.path.insert(0, os.path.join(RAIZ, "plugins", "butler", "hooks", "tests"))
sys.path.insert(0, PORTATIL)

from apoio import rodar_testes  # noqa: E402
import gerar  # noqa: E402
import test_plugin_integrity as integridade  # noqa: E402

# As skills que esta entrega porta (lista do plano). Uma portátil pode citar uma delas antes de ela estar no
# skills.json, porque as entregas chegam uma a uma; nunca uma skill que fica só no plugin.
PORTADAS_NESTA_ENTREGA = {"gerente", "triagem", "pendencias", "novidades", "redigir"}
# O que não depende do ambiente: o mesmo texto nos dois adaptadores.
CAPACIDADES_COMUNS = ("ponto", "duvida", "duvida_frase", "fim", "conferir", "conferir_frase", "sensivel", "pesquisar",
                      "conferir_dados", "conferir_dados_frase", "modo_direto", "sem_historico_frase", "lote_frase",
                      "mudanca_de_fora_frase", "conferir_depois_frase", "so_no_pc",
                      "fora_do_inbox", "pessoa_padrao_frase", "depois_do_fim_frase")


def _arquivos(raiz):
    achados = {}
    for pasta, subpastas, nomes in os.walk(raiz):
        subpastas[:] = [s for s in subpastas if s != "__pycache__"]
        for nome in nomes:
            caminho = os.path.join(pasta, nome)
            achados[os.path.relpath(caminho, raiz).replace(os.sep, "/")] = caminho
    return achados


def _bytes(caminho):
    with open(caminho, "rb") as arquivo:
        return arquivo.read()


def _texto(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


def test_saida_em_dia():
    for ambiente in gerar.AMBIENTES:
        temporaria = tempfile.mkdtemp(prefix="butler-portatil-")
        try:
            gerar.gerar(ambiente, temporaria, RAIZ)
            novos, versionados = _arquivos(temporaria), _arquivos(os.path.join(PORTATIL, ambiente))
            aviso = f"{ambiente}: a saída versionada está defasada; rode `python portatil/gerar.py`"
            assert sorted(novos) == sorted(versionados), f"{aviso} (arquivos: {sorted(novos)} x {sorted(versionados)})"
            for relativo, caminho in novos.items():
                assert _bytes(caminho) == _bytes(versionados[relativo]), f"{aviso} ({relativo})"
        finally:
            shutil.rmtree(temporaria, ignore_errors=True)


def test_portatil_so_cita_skills_portadas():
    config = json.loads(_texto(os.path.join(PORTATIL, "skills.json")))
    assert set(config) <= PORTADAS_NESTA_ENTREGA, sorted(set(config) - PORTADAS_NESTA_ENTREGA)
    for ambiente in gerar.AMBIENTES:
        for relativo, caminho in _arquivos(os.path.join(PORTATIL, ambiente)).items():
            for citada in re.findall(r"\bbutler-([\w-]+)", _texto(caminho)):
                assert citada in PORTADAS_NESTA_ENTREGA, f"{ambiente}/{relativo}: cita butler-{citada}, que não é portada"


def test_adaptadores_sem_vault_especifico():
    pastas = [os.path.join(PORTATIL, "adaptadores")] + [os.path.join(PORTATIL, a) for a in gerar.AMBIENTES]
    vistos = 0
    for pasta in pastas:
        for relativo, caminho in _arquivos(pasta).items():
            vistos += 1
            texto, onde = _texto(caminho), f"{os.path.basename(pasta)}/{relativo}"
            for padrao, tipo in integridade.PROIBIDOS:
                achado = padrao.search(texto)
                assert not achado, f"{onde}: {tipo}: {achado.group(0)}"
            for palavra in set(re.findall(r"[^\W\d_]+", texto.lower())):
                assert hashlib.sha256(palavra.encode("utf-8")).hexdigest()[:16] \
                    not in integridade.NOMES_DE_UM_VAULT, f"{onde}: nome de um vault: {palavra}"
    assert vistos, "nenhum arquivo em portatil/adaptadores nem na saída"


def test_capacidades_comuns_iguais_nos_adaptadores():
    adaptadores = [gerar.ler_adaptador(_texto(os.path.join(PORTATIL, "adaptadores", f"{a}.md")))
                   for a in gerar.AMBIENTES]
    for capacidade in CAPACIDADES_COMUNS:
        assert len({a[capacidade] for a in adaptadores}) == 1, f"{capacidade} difere entre os adaptadores"


if __name__ == "__main__":
    rodar_testes(globals())
