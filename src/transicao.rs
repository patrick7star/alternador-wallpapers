extern crate date_time;
// contiação do módulo ...
mod embaralhamento;
mod datas_especiais;
mod resolve_repeticoes;

// Biblioteca padrão do Rust:
use std::str::FromStr;
use std::time::Duration;
use std::env;
use std::path::{Path, PathBuf};
use std::ffi::{OsString, OsStr};
use std::process::{Output, Command};
// Própria lib.
use super:: banco_de_dados::{le_escolha};
use crate::constantes::{RAIZ, PYTHON};
// Bibliotecas externas:
pub use date_time::date_tuple::DateTuple;

/* também re-exporta função para não ter
 * que importar aqui também. */
use embaralhamento::{sortear, embaralha};
use super::configuracao::{raiz_wallpapers, wallpapers_externos};

type Periodo = (DateTuple, DateTuple);
type Conclusao = Option<f32>;


/* acha todos XML que contém uma transição programada de determinados 
 * wallpapers, geralmente localizados no mesmo diretório de tal. */
pub fn parte_i() -> Vec<PathBuf> {
   // todos arquivos e subdiretórios da RAIZ dada.
   let sua_localizacao = raiz_wallpapers().read_dir().unwrap();

   /* pegando já "wallpapers externos" à raiz, porém filtrando apenas
    * caminhos existentes. */
   let mut arquivos_xml = {
      wallpapers_externos().drain(..)
      .filter(|path| path.exists())
      .collect::<Vec<PathBuf>>()
   };

   // varrendo tal raíz, e colhendo arquivos XML's...
   for dir in sua_localizacao {
      let entrada = dir.unwrap().path();
      let diretorio = entrada.as_path();
      /* se for um diretório, entra nele e varre-o por um padrão, que 
       * é: verificar se há arquivos de imagens e um xml com o nome do 
       * diretório. O algoritmo, por enquanto, só entra um subdiretório
       * atrás de XML's, futuramente a busca será mais profunda. */
      if diretorio.is_dir() {
         // novo iterador de entradas do subdiretório.
         let novas_dir = diretorio.read_dir().unwrap();

         for subdir in novas_dir {
            let entrada = subdir.unwrap().path();
            let caminho_i = entrada.as_path();
            let extensao = {
               caminho_i.extension()
               .unwrap_or(OsStr::new("nada"))
               /*
               Some(string) => string,
               None => OsStr::new("nada"),*/
            };

            if extensao == OsStr::new("xml") {
               arquivos_xml.push(caminho_i.to_path_buf());
               break;
            }
         }
      }
   }

   // retorna todos XML's encontrados.
   return arquivos_xml;
}

/* Seleciona uma nova transição de wallpapers
 * dado o dia. Ele busca antes uma lista quais 
 * foram as transições selecionadas no passado
 * para que, de modo randomico não haja repetiação.
 * O retorno é um caminho('PathBuf') extraido
 * provavelmente da array que os filtra.
*/
fn parte_ii() -> PathBuf {
   // todas transições-de-wallpapers conf.
   let mut todos = parte_i();
   // tem que ser não vázio.
   if todos.is_empty()
      { panic!("nenhum arquivo XML de transição foi encontrado!"); }
   // embalharando dados extraídos.
   embaralha(&mut todos);
   // qual indexar na array.
   let ultimo: u8 = (todos.len()-1) as u8;
   let numero_sorteado = sortear::u8(0..=ultimo);
   // retornando seleção.
   return todos[numero_sorteado as usize].clone();
}

/* computa o percentual quão decorreu 
 * até o momento no período do feriado.
 */
fn percentual(hoje: DateTuple, periodo: Periodo) -> Conclusao {
   // não se pode computar ainda ...
   // depois do período.
   if hoje.to_days() > periodo.1.to_days()
      { return None; }
   // antes do ínicio.
   else if hoje.to_days() < periodo.0.to_days()
      { return None; }

   let a = hoje.to_days() - periodo.0.to_days();
   let t = periodo.1.to_days() - periodo.0.to_days();
   Some((a as f32) / (t as f32))
}

/* retorna o booleano passado, dependendo
 * apenas de quão perto do feriado
 * está. Se está alguns dias, ou no 
 * dia, é certeza que aparecerá os wallpapers
 * especiais para o feriado;  se está 
 * entre 50 à 25 porcento longe do feriádo
 * a probabilidade de um wallpaper do feriado
 * aparecer é 70%; já se está menos da 
 * metade de dias do feriado, a probabilidade
 * cai para 50%, ou seja, pode, ou não
 * aparecer o wallpaper para ele. */
fn avalia_booleano(percentual: f32, valor: bool) -> bool {
   // baseado no período de conclusão.
   if percentual < 0.50 {
      if sortear::bool() { valor }
      else 
         { false }
   } else if percentual >= 0.50 && percentual < 0.75 {
      // probabilidade de 70% porcento.
      if sortear::u8(1..=10) <= 7 { valor }
      else
         { false }
   }
   else 
      // passou de 80% do periódo validação como certa.
      { valor }
}

/* Função específica para um sistema e um ambiente gráfico. Muda tanto para 
 * o modo 'dark' como o 'light', também muda a visualização para uma que 
 * estica o wallpaper. */
fn muda_wallpaper_no_ambiente_gnome_fedora(input: &Path)
{
   let esquema ="org.gnome.desktop.background"; 
   let atributo = "picture-uri";
   let caminhostr = input.to_str().unwrap();

   // Muda a versão dark. Aparentemente, o GNOME Fedora tem ambos.
   Command::new("gsettings")
      .arg("set").arg("org.gnome.desktop.background")
      .arg("picture-uri-dark").arg(caminhostr)
      .spawn().unwrap().wait().unwrap();
	/* Constituindo o comando que roda, então executando ele ...*/
   Command::new("gsettings")
	.args(["set", esquema, atributo, caminhostr].into_iter())
   .spawn().unwrap().wait().unwrap();
}

// O mesmo que acima, porém pensado e testado para o ambiente Ubuntu MATE.
#[allow(dead_code)]
fn muda_wallpaper_no_ambiente_mate_ubuntu(input: &Path)
{
   let esquema = "org.mate.background";
   let atributo = "picture-filename";
   let caminhostr = input.to_str().unwrap();

   Command::new("gsettings")
	.args(["set", esquema, atributo, caminhostr].into_iter())
   .spawn().unwrap().wait().unwrap();
}

/* Trecho cuida essencialmente da mudança da atual transição para uma nova
 * que é passada como argumento. */
fn executa_transicao_de_wallpaper(input: PathBuf, input_a: PathBuf) {
	let caminho = input.as_path();
	/* Mensagem explicando o que foi realizado acima. */
	let nova_selecao = input.file_name().unwrap();
	let ultima_selecao = input_a.file_name().unwrap();

   muda_wallpaper_no_ambiente_gnome_fedora(caminho);
   println!(
      "\nAlternância transição-de-wallpapers automaticamente acionada.
      \r\tSeleção anterior: {:?}
      \r\tArquivo selecionado: {:?}\n",
		ultima_selecao, nova_selecao
   );
}

/** Executa o comando de troca de wallpapers acionando uma 
  * transição-de-wallpapers já pré-configurada. */
pub fn alterna_transicao() {
   let data_de_hoje = DateTuple::today();
   let nova_transicao = resolve_repeticoes::parteIV(data_de_hoje);
	
	if let Ok(ultima_selecao) = le_escolha() {
		executa_transicao_de_wallpaper
			(nova_transicao, ultima_selecao);
	}
}

/** Pega tempo da atual transição em segundos e retorna um 'Duration'. */
pub fn duracao_atual_transicao() -> Duration {
   // pega dos registros último background trocado.
   let escolha:OsString = {
      le_escolha()
      .unwrap()
      .into_os_string()
   };
   // caminho até o script que pega dados do XML.
   let caminho_script = concat!(
      env!("RUST_CODES"),
      "/alternador-wallpapers/",
      "extern_lib/slide_background/xml_info.py"
   );
   // array com bytes do resultado!
   let resultado: Output = {
      Command::new(PYTHON)
      .arg(caminho_script)
      .arg(escolha)
      .output()
      .unwrap()
   };
   let mut decimal = String::new();

   // Removendo quebra-de-linha ...
   // resultado.stdout.pop().unwrap();

   // Formando string com bytes representando número decimal.
   for byte in resultado.stdout.iter() 
      { decimal.push(*byte as char); }
   
   // Convertendo para um decimal ponto-flutuante ...
   match f32::from_str(decimal.as_str()) {
      // Criando 'Duration' com valor recuperado ...
      Ok(segundos) => Duration::from_secs_f32(segundos),
      /* Em caso de erro, sorteio um perído entre uma hora à quatro horas. */
      Err(_) => {
         // limites inferior e superior(1h à 4h).
         let (li, ls): (u64, u64) = (3600, 4*3600);
         let tempo = sortear::u64(li..=ls);
         Duration::from_secs(tempo) 
      }
   }
}


// testes realizados.
#[cfg(test)]
mod tests {
   use super::*;
   extern crate utilitarios;

   use utilitarios::legivel::tempo_legivel;

   #[test]
   fn verifica_xmls_filtrados() {
      let xmls = parte_i();
      assert!(xmls.len() > 0);
      for arq in xmls.iter() 
         { println!("{:#?}", arq.as_path().file_name().unwrap()); }
      assert!(true);
   }

   #[test]
   fn selecao_de_transicao_aleatoria_amostra() {
      for ordem in 1..=100 {
         // nova transição selecionada aleatóriamente.
         let arquivo = parte_ii();
         println!(
            "{:3.0}ª seleção do arquivo: {:#?}", 
            ordem,
            arquivo.as_path()
            .file_name()
            .unwrap()
         );
      }
      assert!(true);
   }

   #[test]
   fn teste_manual_da_funcao_at() {
      alterna_transicao();
      assert!(true)
   }

   #[test]
   fn testa_duracao_atual_transicao() {
      let t = duracao_atual_transicao(); 
      assert!( t > Duration::from_secs(60));
      println!("valor={}", tempo_legivel(t.as_secs(), true));
   }
}
