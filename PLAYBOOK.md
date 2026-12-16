# Playbook: construir o Vigia de Loja do zero

## 1. O que você vai construir

Um programa local que liga gestos em sequência (mão na prateleira, mão junto ao corpo, saída sem passar no caixa) e abre
um aviso para uma pessoa conferir. Nesta versão ele roda numa **loja simulada**; a câmera real é a etapa seguinte.

```mermaid
flowchart LR
  S[Simulação] --> Q[Quadro: id, caixa, pontos do corpo]
  C[Câmera: ainda não testada] -.-> Q
  Q --> R[Regras: zonas, gestos, nota]
  R --> G[Registro em texto, com prazo]
  G --> P[Painel: uma pessoa confere]
```

## 2. Antes de começar

- Python 3.10 ou mais novo e Git. Nenhuma biblioteca.
- Custo: nenhum para o kit. Se uma IA construir com você, ela usa a sua assinatura.
- Testado em Linux com Python 3.12, em 16/12/2026.

## 3. A árvore final

```text
meu-vigia/
├── loja.json               zonas, ajustes e prazo de guarda
├── vigia/
│   ├── __init__.py         versão
│   ├── __main__.py         comandos
│   ├── tipos.py            contrato entre detector e regras
│   ├── loja.py             lê e confere o loja.json
│   ├── regras.py           gestos, nota e níveis
│   ├── simulacao.py        loja desenhada e os 8 casos
│   ├── registro.py         avisos em texto, com prazo
│   ├── detector.py         adaptador de câmera (não testado com imagem real)
│   ├── painel.py           servidor local
│   └── painel.html         a tela
└── tests/test_vigia.py     31 testes
```

## 4. Passos

Cada passo traz os arquivos do repositório e o pedido para quem prefere que a IA escreva a sua própria versão. Os dois
caminhos terminam na mesma conferência.

### Passo 1. Preparar a pasta — 🧠 você

```bash
git clone https://github.com/inematds/vigia-de-loja.git referencia
mkdir -p meu-vigia/vigia meu-vigia/tests
cd meu-vigia
cp ../referencia/vigia/__init__.py vigia/
touch tests/__init__.py
```

Conferência: `ls` → `tests  vigia`

### Passo 2. O contrato e as zonas — 🤖 Claude Code ou Codex

O detector diz só onde estão as pessoas. Essa separação permite trocar a simulação pela câmera sem mexer nas regras.

```bash
cp ../referencia/loja.json .
cp ../referencia/vigia/tipos.py ../referencia/vigia/loja.py vigia/
```

Pedido para a IA:

```text
Crie vigia/tipos.py com Pessoa(id, caixa, pontos) e Quadro(t, pessoas), imutáveis. Cada ponto do corpo é (x, y, confiança). Crie vigia/loja.py que lê loja.json (tela, zonas do tipo prateleira, caixa, saida e equipe, ajustes das regras e guardar_dias) e recusa arquivo errado com uma frase que diga o que corrigir.
```

Conferência: `python3 -c "from vigia.loja import carregar; print(len(carregar('loja.json').zonas))"` → `5`

### Passo 3. As regras — 🤖

```bash
cp ../referencia/vigia/regras.py vigia/
```

As três decisões que evitam erro:

- Braço esticado, para a mão solta de quem passa na frente da prateleira não contar.
- Falha curta do detector faz parte do gesto; câmera travada, não.
- A sequência decide o alerta. Nota alta sozinha nunca alerta.

Pedido para a IA:

```text
Crie vigia/regras.py sem arquivo, rede nem relógio: o tempo vem no quadro. Detecte mão na prateleira (punho na zona, com o braço esticado), mão junto ao tronco, pés no caixa por 3 s e pés na saída. Cadeia: pegou (nota 20), escondeu (65), saiu sem passar no caixa (+35, alerta). Caixa ou devolução zeram. A nota cai pela metade a cada 5 minutos. Quem pisa na zona da equipe fica de fora. Nunca use roupa, rosto ou aparência.
```

Conferência: `python3 -c "from vigia.regras import dentro; print(dentro((5,5),((0,0),(10,0),(10,10),(0,10))))"` → `True`

### Passo 4. A loja simulada — 🤖

```bash
cp ../referencia/vigia/simulacao.py vigia/
```

Pedido para a IA:

```text
Crie vigia/simulacao.py: bonecos andando numa planta, 10 quadros por segundo, com tremor e pontos faltando. Ela entrega só id, caixa e pontos do corpo, nunca o nome do gesto. Casos: olhou e saiu; pegou e pagou; pegou e devolveu; pegou, escondeu e saiu; equipe repondo; guardou e pagou; guardou e devolveu; mexeu na prateleira e guardou o celular (alerta falso conhecido). Crie também planta_serve(loja), que roda os casos sem tremor e devolve False quando as zonas não são as da planta dos bonecos.
```

Conferência: `python3 -c "from vigia.simulacao import CASOS; print(len(CASOS))"` → `8`

### Passo 5. Registro, painel, adaptador e comandos — 🤖

```bash
cp ../referencia/vigia/registro.py ../referencia/vigia/painel.py ../referencia/vigia/painel.html vigia/
cp ../referencia/vigia/detector.py ../referencia/vigia/__main__.py vigia/
```

Pedido para a IA:

```text
Crie o registro em JSONL sem imagem nem nome, com apagamento depois de guardar_dias e o relógio recebido de fora para dar para testar. Crie um painel com http.server só em 127.0.0.1, que recuse Host e Origin de outros sites, com a planta, a sequência, a nota e a fila com os botões "Nada de errado" e "Merece atenção". Escreva SIMULAÇÃO em toda tela simulada. Crie o adaptador Ultralytics com import dentro da classe; ele para se o arquivo do modelo não existir. Não instale nem baixe nada.
```

Conferência: `python3 -m vigia simular pegou_escondeu_saiu` → última linha `1 de 1 casos com o resultado esperado`

### Passo 6. Os testes — ⚙️ script

```bash
cp ../referencia/tests/test_vigia.py tests/
python3 -m unittest
python3 -m vigia simular
```

Conferência: `Ran 31 tests` e `OK`; depois `8 de 8 casos com o resultado esperado`

### Passo 7. Abrir o painel — 🧠 você

```bash
python3 -m vigia painel
```

Conferência: abra `http://127.0.0.1:8765`, escolha "Pegou, escondeu e saiu" e aperte Rodar. O alerta entra na fila por
volta dos 12 segundos. Pare com Ctrl+C.

## 5. Agendamento e monitoramento

Com o painel aberto, a limpeza roda de hora em hora. Se ele ficar fechado, agende uma limpeza por dia no Linux com
`crontab -e` (troque o caminho pelo da sua pasta):

```text
0 3 * * * cd /caminho/meu-vigia && python3 -m vigia limpar
```

Para saber se rodou: `python3 -m vigia limpar` mostra quantos avisos saíram. Para parar, apague a linha do crontab.

## 6. Quando der errado

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `não deu para abrir a porta 8765` | outro painel já está aberto | `python3 -m vigia painel --porta 8766` |
| `faltam zonas do tipo: ...` | o `loja.json` ficou sem prateleira, caixa ou saída | desenhe a zona que falta |
| um gesto some em alguns testes | falha curta do detector interrompia a contagem | as regras contam a falha de até 0,35 s como parte do gesto (`folga`) |
| `modelo não encontrado` | o modo câmera não baixa modelo | veja "Câmera" no README; a etapa ainda não foi testada |

## 7. Próximos passos

- Mudar os ajustes em `regras` no `loja.json` e ver o efeito com `python3 -m vigia medir`.
- Redesenhar as zonas só quando houver câmera: os bonecos andam na planta de exemplo, e a simulação recusa outra.
- Trocar o detector: qualquer classe com `.simulacao` e `.quadros()` serve.
- Testar com gravação permitida, medir os alertas falsos e só então decidir se vale ligar a câmera.
