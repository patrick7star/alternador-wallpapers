#!/usr/bin/python3 -O
"""
   Ao invés de copiar e renomear toda vez as bibliotecas rust compiladas, de
 forma puramente manual, em uma dada arquitetura, para algum subdiretório da 
 pasta 'lib' do Rust referente a tal arquitetura é claro. Iremos automatizar
 tal processo com um script. 
"""

import platform, shutil, os, glob
from pathlib import (PosixPath as Path)


sistema = platform.system().lower()
maquina = platform.machine()
nome_do_diretorio = "{}_{}".format(sistema, maquina)
DESTINO = Path("lib", nome_do_diretorio, "binaries")
if __debug__:
	DIRETORIO_FONTE = Path("target/debug/deps")
else:
   print("As cópias serão da versão release, pois a flag '-OO' foi acionada.")
   DIRETORIO_FONTE = Path("target/release/deps")
PADRAO = DIRETORIO_FONTE.joinpath("lib*.rlib")

if __debug__:
   existencia = DIRETORIO_FONTE.exists()

   print("""
      \rQual é a atual máquina: {}
      \rEle existe '{}'? {}
      \rFonte de bibliotecas compiladas existe? {}
      """.format(maquina, DESTINO.parent, DESTINO.exists(), existencia
      )
   )

   print("\nTodos candidatos a copia:")
   for entry in glob.glob(str(PADRAO)):
      print("\t\b\b\b-", entry)
   print("")

def cria_diretorio_se_necessario() -> None:
   # Verifica se o diretório já é existente, se não, então o cria.
   try:
      os.makedirs(DESTINO)
   except FileExistsError:
      print("O diretório '{}' já existe.")
   finally:
      assert(DESTINO.exists())


def apara_este_grande_id_do_nome(caminho: Path) -> Path:
   """
      Você pode observar, que há algo bem estranho concatenado ao seu nome. 
    Por isso, vamos arrancar isso, e deixar apenas o nome normal. Como está
    entre um ponto(.) e um traço(-), tal operação fica bastante razoável.
   """
   diretorio = caminho.parent
   atual_nome = str(caminho.name)
   # Vem pela esquerda para achar o traço, e pela direita pelo ponto.
   p = atual_nome.index('-')
   q = atual_nome.rindex('.')
   # Copia tudo, menos este trecho. Então, forma o novo caminho com tal.
   novo_nome = atual_nome[0:p] + atual_nome[q:]

   return diretorio.joinpath(novo_nome)

def renomea_todos_libs_copiadas() -> None:
   caminho = destino.joinpath("./*.rlib")
   lista_de_binarios = glob.glob(str(caminho))

   print("\nAplicando processo de renomeação ...")

   for entrada in lista_de_binarios:
      In = Path(entrada)
      Out = apara_este_grande_id_do_nome(In)

      # Pode pode também ser um caminho absoluto.
      In.rename(Out)
      print("\t\b\b{} ==> {}".format(In.name, Out.name))
      # Confirma renomeação.
      assert(not In.exists())
      assert(Out.exists())

   print("\n... processo terminado.\n")

def cria_hard_linques_sem_o_codigo() -> None:
   regex = DESTINO.joinpath("./*.rlib")
   lista_das_novas_fontes = glob.glob(str(regex))

   print(
      "\nLincado vários binários referente na base do diretório com um " + 
      "nome mais limpo."
   )

   for entrada in lista_das_novas_fontes:
      In = Path(entrada)
      Out = apara_este_grande_id_do_nome(In)
      # Reprocessa saída para ir um diretório acima. Faz um linque no
      # diretório 'pai' do subdiretório com binários.
      base = Out.parent.parent
      Out = base.joinpath(Out.name)

      # Pode pode também ser um caminho absoluto.
      Out.hardlink_to(In)
      print("\t\b\b'{}' \u27fe '{}'".format(In.name, Out.name))

      # Confirma renomeação.
      assert(Out.exists())

   print("\n... processo terminado.\n")

def salva_depedencias_ja_compiladas() -> None:
   """
   Método bem mais direto. Não precisa das cópias, apenas vai no repositório
   com as lib já compilada, então linca(hardlink) ao diretório de 'lib' que 
   representa o sistema e arquitetura do processador.
   """
   regex = str(PADRAO)
   #lista_das_novas_fontes = glob.glob(regex)
   SETA_UNICODE = '\u27fe'

   print(
      "\nLincado vários binários referente na base do diretório com um " + 
      "nome mais limpo."
   )

   #for entrada in lista_das_novas_fontes:
   for entrada in bibliotecas_compiladas_no_projetos():
      In = Path(entrada)
      Out = apara_este_grande_id_do_nome(In)
      base = DESTINO.parent
      Out = base.joinpath(Out.name)

      # Pode pode também ser um caminho absoluto.
      Out.hardlink_to(In)
      print("\t\b\b'{}' {} '{}'".format(In.name, SETA_UNICODE, Out.name))

      # Confirma renomeação.
      assert(Out.exists())

   print("\n... processo terminado.\n")

def bibliotecas_compiladas_no_projetos() -> list[Path]:
   output = []
   RAIZ_DE_VARREDURA = Path("./target")

   assert RAIZ_DE_VARREDURA.exists()

   for (raiz, _, arquivos) in os.walk(RAIZ_DE_VARREDURA):
      for arquivo in arquivos:
         if arquivo.endswith(".rlib"):
            caminho = Path(raiz).joinpath(arquivo)

            if caminho.exists():
               output.append(caminho)
   return output
# === === ===  === === === === === === === === === === === === === === ====
#                       Testes unitários
# === === ===  === === === === === === === === === === === === === === ====
import unittest

class NovaAbordagemDeVarredura(unittest.TestCase):
   def runTest(self):
      for (raiz, dirs, arquivos) in os.walk("./target"):
         for arquivo in arquivos:
            if arquivo.endswith(".rlib"):
               caminho = Path(raiz).joinpath(arquivo)
               self.assertTrue(caminho.exists())
               print(caminho)

class SalvaDependenciasJaCompiladas(unittest.TestCase):
   """
     O novo método evita a cópia, apenas cria um hardlink, que no final,
   fica o mesmo. A cópia inicial é algo totalmente desnecessária, justamente
   por estarmos tratando de hard-linques.
   """
   def setUp(self):
      cria_diretorio_se_necessario()

   def tearDown(self):
      destino = DESTINO.parent
      regex = str(destino.joinpath("*.rlib")) 
      lista = glob.glob(regex)

      print("Local:", destino)
      print("Quantia:", len(lista))

      for item in lista:
         Path(item).unlink()

      print("Quantia:", len(glob.glob(regex)))

   def runTest(self):
      salva_depedencias_ja_compiladas()

# === === ===  === === === === === === === === === === === === === === ====
#                       Execução do Script
# === === ===  === === === === === === === === === === === === === === ====
if __name__ == "__main__":
   print(
      """
      \rFaz uma cópia das bibliotecas que foram compiladas nesta máquina.
      \rEles estarão localizadas em 'lib', no diretório da devida arquitetura
      \re OS. O processo é mais direto, pois corta a antiga cópia, que parece
      \rdesnecessária, pois a lincagem já é realizada com 'hardlink'. O outro
      \rera com simbólicos, depois foi transportado para este, por a cópia
      \rde bibliotecas inicialmente. O código foi revisto, e aperfeiçoado.
      """
   )
   print("Local:", DESTINO.parent)
   cria_diretorio_se_necessario()
   # Remove diretório desnecessário neste algoritmo.
   DESTINO.rmdir()
   salva_depedencias_ja_compiladas()


