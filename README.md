# Vigia de Loja

[![Vigia de Loja: pegou, escondeu e saiu sem pagar, você recebe o aviso. Versão 1: loja simulada](guia/assets/banner.jpg)](https://inematds.github.io/vigia-de-loja/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Enquanto você atende, alguém pode pegar um produto, esconder e sair sem pagar. O Vigia de Loja é um kit grátis para dono
de loja pequena: ele acompanha os gestos, liga um ao outro (mão na prateleira, mão junto ao corpo, saída sem passar no
caixa) e abre um aviso para uma pessoa conferir. **Esta versão roda numa loja simulada, com bonecos.** A ligação com a
câmera está escrita, mas não foi testada com imagem real. Para usar a simulação basta o Python 3.10 ou mais novo.

## 📖 Guia de uso

Guia completo, sem nada técnico: **https://inematds.github.io/vigia-de-loja/guia/**

Construir do zero: [PLAYBOOK.md](PLAYBOOK.md)

## Para começar sem programar

Você precisa de um computador com o [Claude Code](https://code.claude.com/docs/en/setup) ou o
[Codex](https://developers.openai.com/codex/cli), que podem exigir assinatura paga. Abra um dos dois numa pasta sua e cole:

```text
Leia o repositório https://github.com/inematds/vigia-de-loja (comece pelo README). Me explique em linguagem simples o que o Vigia de Loja faz hoje, o que ainda é simulação e o que ele erra. Não instale nem mude nada antes do meu sim. Com o meu sim: baixe o kit numa pasta minha, rode os testes, me mostre que passaram e abra o painel da loja simulada no meu navegador. Rode comigo as 8 cenas e explique por que cada uma deu Normal ou Alerta. Não baixe modelo de IA, não ligue câmera e não use serviço pago sem eu pedir. Lembre sempre: alerta é pedido de conferência, não acusação.
```

## Uso responsável e privacidade

- **Alerta não é acusação.** Ele diz que três gestos aconteceram em sequência. Uma pessoa confere a gravação antes de
  qualquer abordagem. O programa nunca deve bloquear, denunciar ou expor alguém sozinho.
- **Sem reconhecimento facial.** Cada pessoa é um número do rastreamento, sem ligação com visitas anteriores.
- **Sem perfil por aparência.** Roupa, cor da pele, idade e gênero não entram em nenhuma regra. A equipe é reconhecida
  pela zona em que pisa, não pelo uniforme.
- **Sem imagem guardada.** O registro é texto: hora, gestos, nota e a resposta de quem conferiu. O painel mostra bonecos.
- **Prazo de guarda.** Cada aviso se apaga depois de `guardar_dias` (7 no kit). A limpeza roda ao abrir o painel, de
  hora em hora e a cada aviso novo. Com o programa desligado, ela espera a próxima abertura ou o comando `limpar`.
- **Aviso de câmera.** Ponha uma placa visível na entrada e diga para que a câmera serve.
- **LGPD.** Imagem e movimento de pessoas são dados pessoais. Antes de usar com câmera, confirme com quem cuida da parte
  jurídica da loja: a finalidade, o prazo, quem tem acesso e como atender quem pedir informação.
  [Texto da lei](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## O que ele erra

- **Alerta falso:** a pessoa mexe na prateleira, deixa o produto e guarda o próprio celular. Os gestos são iguais. O caso
  está na simulação (`celular_no_bolso`) e o teste garante que ele continue documentado.
- Também dão alerta falso: segurar o produto contra o peito ou cruzar os braços logo depois de tocar na prateleira.
- **Não vê:** mão escondida atrás de alguém, produto posto em bolsa ou carrinho, pessoa que sai do quadro e volta com
  outro número, quem para no caixa e paga só uma parte, cliente que pisa na área da equipe.
- **Sinal velho:** a nota cai pela metade a cada 5 minutos. Quem esconde e demora mais de uns 4 minutos e meio para sair
  não gera alerta. O ajuste é `meia_vida`.
- **Câmera real:** nenhum teste até agora. Não há taxa de acerto, e os números abaixo medem só as regras, com bonecos.

| Leitura dos pontos do corpo (simulação) | Resultado esperado |
|---|---|
| boa (tremor 1 px, 3% dos pontos faltando) | 1600 de 1600 |
| média (tremor 2 px, 5% faltando) | 1584 de 1600 |
| ruim (tremor 3 px, 10% faltando) | 1456 de 1600 |

Medido em 16/12/2026 com `python3 -m vigia medir`: 8 casos, 200 vezes cada. "Esperado" inclui o alerta falso conhecido.

## Quanto custa

O guia e o kit são gratuitos, e a loja simulada roda no seu computador sem cobrança por uso. Para a IA instalar por você, é preciso ter o Claude Code ou o Codex, que podem exigir assinatura paga: confira o preço no site oficial. Quem usa o terminal só precisa do Python.

- **🧠 IA:** O Claude Code ou o Codex lê o kit, instala com o seu sim e explica as cenas. Isso gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** A loja simulada, as regras, o painel, os avisos e os testes rodam no seu computador, só com Python. Não gastam IA.

## O que vem no kit

Este kit serve para você ver, numa loja simulada, como um programa liga os gestos de pegar, esconder e sair sem passar no caixa e chama uma pessoa para conferir. Para isso, você recebe:

**As peças principais**

- **[Regras dos gestos](vigia/regras.py)**: ligam mão na prateleira, mão junto ao corpo e saída sem passar no caixa; os três, com nota alta, abrem o alerta.
- **[Painel da loja](vigia/painel.html)**: mostra no navegador a planta, os bonecos, a sequência de gestos, a nota de atenção e a fila para conferir.
- **[Loja simulada com 8 cenas](vigia/simulacao.py)**: mostra bonecos que pagam, devolvem ou escondem, e inclui um alerta falso já conhecido.
- **[Registro dos avisos](vigia/registro.py)**: guarda hora, gestos, nota e a sua resposta, sem imagem nem nome, e apaga cada aviso depois do prazo.
- **[Ficha da loja](loja.json)**: define as zonas da planta (prateleiras, caixa, saída e equipe), os ajustes das regras e os dias de guarda.

**O que vem junto**

- **[Playbook com pedidos prontos](PLAYBOOK.md)**: ensina a montar o projeto do zero, em 7 passos, com textos para colar na IA e uma conferência em cada passo.
- **[Medidor das regras](vigia/__main__.py)**: piora de propósito a leitura dos bonecos e conta quantas cenas ainda dão o resultado esperado.
- **[31 testes automáticos](tests/test_vigia.py)**: conferem as 8 cenas, a nota, o prazo de guarda, o registro sem imagem e o painel fechado a outros sites.
- **[Ligação com a câmera (não testada)](vigia/detector.py)**: traz o código que leria uma câmera ou vídeo; falta testar com imagem real e exige programas à parte.

---

## Instalação técnica

### Pré-requisitos

- Python 3.10 ou mais novo. Nenhuma biblioteca a instalar.
- Testado em Linux com Python 3.12, em 16/12/2026.

### Baixar, testar e abrir

```bash
git clone https://github.com/inematds/vigia-de-loja.git
cd vigia-de-loja
python3 -m unittest            # Ran 31 tests ... OK
python3 -m vigia simular       # 8 de 8 casos com o resultado esperado
python3 -m vigia painel        # abra http://127.0.0.1:8765
```

### Comandos

| Comando | O que faz |
|---|---|
| `python3 -m vigia simular [caso]` | roda os casos no terminal, gesto por gesto |
| `python3 -m vigia medir` | piora a leitura de propósito e conta os acertos das regras |
| `python3 -m vigia painel [--porta N]` | painel local com a simulação |
| `python3 -m vigia limpar` | apaga agora o que passou do prazo |
| `python3 -m vigia camera --fonte X --modelo Y` | câmera ou vídeo; **não testado com imagem real** |

A simulação só roda na planta de exemplo, porque os bonecos andam por caminhos fixos; com outras zonas, os comandos
param e explicam. Os ajustes em `regras` podem mudar à vontade. `--loja arquivo.json` e `--dados arquivo.jsonl` vêm antes do comando: `python3 -m vigia --loja ajustes.json painel`.

### Como funciona por dentro

```text
detector (simulação ou câmera) -> Quadro(t, pessoas: id, caixa, pontos do corpo)
   -> regras (zonas + gestos + nota) -> eventos -> registro (texto, com prazo) -> painel (uma pessoa confere)
```

| Arquivo | Para que serve |
|---|---|
| `loja.json` | tamanho da tela, zonas, ajustes das regras e prazo de guarda |
| `vigia/tipos.py` | o contrato entre detector e regras |
| `vigia/loja.py` | lê o `loja.json`, explica o que está errado e lista todos os ajustes |
| `vigia/regras.py` | a cadeia de gestos, a nota com decaimento e os níveis; sem arquivo, rede ou relógio |
| `vigia/simulacao.py` | a loja desenhada e os 8 casos; entrega só o que uma câmera entregaria |
| `vigia/detector.py` | adaptador Ultralytics (pose + ByteTrack), com import tardio |
| `vigia/registro.py` | avisos em texto, com apagamento automático |
| `vigia/painel.py`, `painel.html` | servidor local e a tela |
| `tests/test_vigia.py` | os testes |

A nota: ir à prateleira leva a 20, mão junto ao corpo leva a 65, sair sem passar no caixa soma 35. De 50 para cima é
SUSPEITO (a sequência, não a pessoa). ALERTA exige os três gestos e nota de 70 para cima. Passar 3 segundos no caixa ou
devolver zera.

### Câmera (próxima etapa)

O adaptador precisa da biblioteca `ultralytics` e de um arquivo de modelo de pose. **O kit não instala nem baixa nada
disso**: sem o arquivo do modelo, ele para com uma explicação. Antes de usar: leia a licença da Ultralytics (AGPL-3.0 ou
comercial), redesenhe as zonas no `loja.json` sobre a imagem da sua câmera, mantenha em `tela` a mesma proporção do
vídeo e garanta pelo menos 4 quadros por segundo. Outro detector serve, desde que tenha `.simulacao` e `.quadros()`.

### Testes

Os 31 testes cobrem os 8 casos com 50 tremores diferentes cada, a equipe sem a zona da equipe (tem de virar alerta), a
nota velha, a câmera travada, o prazo de guarda, o registro sem imagem, o painel recusando outros sites e a garantia de
que nenhum modelo é carregado.

## O processo, do início ao fim

1. 🧠 **Zonas no `loja.json`:** a planta de exemplo já vem pronta. As zonas da sua loja só entram no modo câmera.
2. ⚙️ **Testar as regras:** `python3 -m unittest` e `python3 -m vigia simular`.
3. ⚙️ **Abrir o painel:** `python3 -m vigia painel`. O detector entrega os pontos, as regras dão a nota e o alerta entra na fila.
4. 🧠 **Conferir:** olhar a gravação do horário e marcar "Nada de errado" ou "Merece atenção".
5. ⚙️ **Apagar no prazo:** automático com o painel aberto; `python3 -m vigia limpar` num agendamento, se ele ficar fechado.
6. 🧠 **Guia:** o texto muda no PT, passa pelo tradutor e vai para `guia/`, `guia/en/` e `guia/es/` no mesmo commit.
7. 🧠 **Próxima etapa:** aprovar o modelo de pose, testar com gravação permitida e só então falar em câmera real.
