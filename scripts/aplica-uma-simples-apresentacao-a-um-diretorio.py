"""
   Como eu sempre mexo nisso, mudo de diretório e tal. Tento manter a versão
 'release' rodando, mas algo sempre acontece, então sempre tenho de algum
 modo interromper o programa.

   Este script aqui executa uma apresentação simples de forma indefinida, ou
 até pelo menos você acione outro. Ele não usa o XML, apenas carrega na 
 memória os wallpapers, escolhe um randomicamente, transitado um tempo, 
 também de forma aleatória, troca pelo o outro não escolhido.

   Ele tem dois modos: o primeiro, após a exibição de todos wallpapers, ele
 simplesmente fica no último, encerra o programa, então acaba a transição; 
 o outro é recomeçar a exibição. Neste caso não será a mesma, ele simplesmente
 carrega todos wallpapers novamente, e retirar um por um, não na mesma 
 sequência que o anterior até acabar,... então o ciclo reinicia novamente.

   O script funcionará apenas pensando no GNOME shell, justamente porque não
 encontrei uma versão de slideshow nele, pelo menos não nativa.
"""

from os import (getenv)
from pathlib import (Path)
from unittest import (TestCase, skip)
from subprocess import (Popen)
from time import (sleep)
from random import (randint)
from sys import (argv as Argumentos)


class Apresentacao:
   """
   Carrega todos wallpapers do diretório passado, então aguarda a chamada
   para invocar um por um até que eles se esgotem.
   """
   def __init__(self, diretorio: Path) -> None:
      assert isinstance(diretorio, Path)
      assert diretorio.is_dir()
      
      self.diretorio = diretorio
      self.universo = set(
         filter(
            lambda p: not str(p).endswith('.xml'),
            self.diretorio.iterdir()
            )
         )

   def __str__(self):
      nome = self.diretorio.name
      TAB = "\n\t\b\b- "
      iteracao = map(
            lambda item: str(item).title(),
            map(
               lambda path: path.name, 
               self.universo
               )
            )
      return (str(nome).capitalize() + ':' + TAB) + TAB.join(iteracao)

   def _muda_wallpapper(self) -> None:
      remocao = self.universo.pop()
      caminho = str(remocao.absolute())

      print("Wallpaper Escolhido: '%s'" % str(remocao.name))

      modo_light = Popen([
         "gsettings", "set", "org.gnome.desktop.background",
         "picture-uri", caminho
      ])
      modo_dark = Popen([
         "gsettings", "set", "org.gnome.desktop.background",
         "picture-uri-dark", caminho
      ])
      modo_light.wait()
      modo_dark.wait()

      if (modo_light.returncode == 0) and (modo_dark.returncode == 0):
            print("Picture-Uri(light|dark) alterados.")
      else:
         if modo_dark.returncode != 0:
            print("Algum erro aconteceu em picture-uri(dark)!")
         if modo_light.returncode != 0:
            print("Algum erro aconteceu em picture-uri(light)!")

   def __call__(self):
      if __debug__:
         TEMPO_DE_TRANSICAO = 10
      else:
         unitario = randint(5, 10)
         TEMPO_DE_TRANSICAO = unitario * 60
         
      if len(self.universo) > 0:
         self._muda_wallpapper()
         sleep(TEMPO_DE_TRANSICAO)
         return None
      raise StopIteration("Sem mais wallpapers")


if __name__ == "__main__":
   if getenv("DESKTOP_SESSION") is None:
      raise OSError("Não é o GNOME!")
   else:
      print("Ambiente Gráfico: '%s'" % getenv("DESKTOP_SESSION"))

   if __debug__: print(Argumentos)

   diretorio = Path(Argumentos[1])
   nova = Apresentacao(diretorio)

   while True:
      try:
         nova()
      except StopIteration:
         print("Fim da Apresetanção.")
         break
      finally: pass


class ApresentacaoAbstracao(TestCase):
   def runTest(self):
      BASE = Path(getenv("HOME"))
      caminho = BASE.joinpath("Pictures/animais")
      instancia = Apresentacao(caminho)

      print(instancia)

@skip("Muda recursos da máquina de forma bruta")
class ExecucaoDaApresentacao(TestCase):
   def runTest(self):
      BASE = Path(getenv("HOME"))
      caminho = BASE.joinpath("Pictures/food_wallpapers")
      instancia = Apresentacao(caminho)

      while True:
         try:
            instancia()
         except StopIteration:
            print("Fim da Apresetanção.")
            break
         finally: pass
