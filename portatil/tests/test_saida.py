"""Saída das skills portáteis: a versionada em `portatil/<ambiente>/` está em dia com a fonte, só cita skills portadas
e nem ela nem os adaptadores trazem algo de um vault específico."""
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

# O que não depende do ambiente: o mesmo texto nos dois adaptadores.
CAPACIDADES_COMUNS = ("ponto", "duvida_frase", "duvida_pergunta_frase", "fim", "fim_frase", "conferir",
                      "conferir_frase", "sensivel", "pesquisar", "conferir_dados", "conferir_dados_frase",
                      "modo_direto", "sem_historico_frase", "lote_frase", "mudanca_de_fora_frase",
                      "conferir_depois_frase", "so_no_pc", "fora_do_inbox", "pessoa_padrao_frase",
                      "depois_do_fim_frase", "desfazer_frase", "desfazer_triagem", "liberar_sensivel",
                      "plano_do_grupo_frase", "fichar_nome_frase")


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
    # As skills portadas são as chaves de portatil/skills.json; uma portátil não cita nenhuma de fora dela.
    portadas = set(json.loads(_texto(os.path.join(PORTATIL, "skills.json"))))
    for ambiente in gerar.AMBIENTES:
        for relativo, caminho in _arquivos(os.path.join(PORTATIL, ambiente)).items():
            for citada in re.findall(r"\bbutler-([\w-]+)", _texto(caminho)):
                assert citada in portadas, f"{ambiente}/{relativo}: cita butler-{citada}, que não é portada"


def test_adaptadores_sem_vault_especifico():
    pastas = [os.path.join(PORTATIL, "adaptadores")] + [os.path.join(PORTATIL, a) for a in gerar.AMBIENTES]
    vistos = 0
    for pasta in pastas:
        for relativo, caminho in _arquivos(pasta).items():
            vistos += 1
            achado = integridade.achado_de_vault(_texto(caminho))
            assert not achado, f"{os.path.basename(pasta)}/{relativo}: {achado}"
    assert vistos, "nenhum arquivo em portatil/adaptadores nem na saída"


def test_nenhuma_linha_gerada_termina_em_espaco():
    for ambiente in gerar.AMBIENTES:
        for relativo, caminho in _arquivos(os.path.join(PORTATIL, ambiente)).items():
            for numero, linha in enumerate(_texto(caminho).split("\n"), 1):
                assert linha == linha.rstrip(), f"{ambiente}/{relativo}, linha {numero}: termina em espaço"


def test_capacidades_comuns_iguais_nos_adaptadores():
    adaptadores = [gerar.ler_adaptador(_texto(os.path.join(PORTATIL, "adaptadores", f"{a}.md")))
                   for a in gerar.AMBIENTES]
    for capacidade in CAPACIDADES_COMUNS:
        assert len({a[capacidade] for a in adaptadores}) == 1, f"{capacidade} difere entre os adaptadores"


if __name__ == "__main__":
    rodar_testes(globals())
