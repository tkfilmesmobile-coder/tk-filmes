# Acervo do portfólio (tkfilme.com.br/portfolio)

O portfólio mostra as entregas da TK que estão no Google Drive, separadas por nicho. Nasceu em 2026-12-16
(pedido da Talyta: paredão de miniaturas na entrada, portas, corredor geral, corredor por nicho, corredor de artes,
WhatsApp com mensagem por corredor, e aviso quando juntar entrega nova).

## O caminho de uma entrega até o site

1. **catalogar.py** lê `H:\Meu Drive` e anota cada entrega em `catalogo.json` (fica no PC, fora do git), com 6 quadros
   em `folhas/`. Bruto, b-roll, arquivo, documento e nome de câmera ficam de fora (regra `FORA` e `CAMERA` no script).
   O nicho sai da pasta do cliente (tabela `NICHOS`); cliente novo precisa de uma linha nova ali.
2. **Revisão** (Claude olhando as pranchas): cada item ganha em `revisao.json` se entra, estilo, descrição curta,
   destaque (1 a 3) e correção de nicho. **Fica fora:** paciente reconhecível, criança, bruto, cópia, quebrado,
   documento ou placa legível. Na dúvida, fora. A legenda nunca leva nome de cliente.
3. **montar.py** converte o que entrou (`midia/`, fora do git): trecho de 4 s em loop, capa, versão com som (até 90 s),
   arte em 720 px, o paredão (`mosaico.mp4`) e `acervo.json` (nichos, itens e a ordem de cada corredor).
4. **tk-filmes/bio/publicar.py** junta bio + calculadora + portfólio e gera `tk-filmes/bio/publicar/site-tkfilme.zip`.
   A Talyta envia na Cloudflare: projeto `black-frog-db5f` → New deployment.

## O site

- `tk-filmes/portfolio-site/index.html`: entrada (celular, lente, paredão de miniaturas, portas).
- `tk-filmes/portfolio-site/corredor/index.html?c=<corredor>`: `geral`, `artes` ou o slug do nicho.
  A mensagem do WhatsApp muda com o corredor (função `mensagem`).
- O protótipo antigo (`tk-filmes/site-prototipo-dez/`) não é mais usado na publicação.

## A rotina

**verificar.py** roda todo dia (Agendador do Windows no PC kumyt, se estiver ligado): cataloga o que é novo e,
a cada 10 entregas sem revisão, deixa recado em `_memoria/recados/` e um aviso do Windows, com as pranchas
prontas em `revisar/`. Ela não revisa nem publica: entrega nova só vai pro ar depois da revisão.

Pra revisar: abrir o Claude Code e pedir "revisa as entregas novas do portfólio". Ele lê `pendentes.json`,
olha as pranchas de `revisar/`, acrescenta em `revisao.json`, roda `montar.py` e `publicar.py`.
