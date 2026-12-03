# Avatares de Arton

Módulo do Foundry VTT (v13, sistema Tormenta20 1.5.015) com os **20 avatares dos deuses do Panteão**, do Capítulo 3 de *Deuses de Arton*, como ameaças prontas: atributos, defesas, perícias, ataques e todas as habilidades como poderes na ficha.

Aharadak, Allihanna, Arsenal, Azgher, Hyninn, Kallyadranoch, Khalmyr, Lena, Lin-Wu, Marah, Megalokk, Nimb, Oceano, Sszzaas, Tanna-Toh, Tenebra, Thwor, Thyatis, Valkaria e Wynna.

> Conteúdo do livro *Deuses de Arton* (Jambô). Repositório **privado**, para uso na mesa de quem tem o livro.

## Instalação

Como o repositório é privado, o Foundry não consegue baixar pelo manifesto. Em cada versão:

1. Baixe `module.zip` na página de releases do GitHub (logado).
2. Descompacte em `Data/modules/t20-avatares-de-arton/` no servidor (substituindo a versão anterior).
3. Reinicie o mundo e ative o módulo.

## Observações

- Avatares de **ND S / S+** ficam com ND 20 no campo do sistema; o valor original (`S`, `S+`) está em `flags.t20-avatares-de-arton.nd` e na biografia.
- O token já vem com `actorLink` ligado e disposição amistosa, pensando em avatares controlados por jogadores. Para usar como inimigo, troque a disposição.
- Retratos: coloque `assets/retratos/<chave>.webp` (por exemplo `tanna-toh.webp`) e gere de novo; ficha e token passam a usar a imagem.

## Desenvolvimento

```bash
python tools/extrair.py "caminho/T20-Deuses-de-Arton-v1-1.pdf"   # regenera src/avatares/*.json (precisa de pymupdf)
npm install
npm run build                                                    # packs/ + dist/module.zip
```

Os ataques, o ND e a lista de habilidades de cada avatar ficam na tabela `AVATARES` em `tools/extrair.py`; o resto vem do PDF. A marca d'água pessoal do PDF é descartada na extração.

### Release

Suba a versão em `package.json`, escreva a seção `## <versão>` no `CHANGELOG.md` e faça push na `main`. O workflow **Release** compila os compêndios e publica `module.zip` e `module.json` na tag `v<versão>`.

## Tela inicial

`assets/tela-inicial.webp` (1920×1080) mostra os 20 deuses em arco sobre um céu cósmico, com "O Retorno dos Deuses" no centro. Ela tem dois usos:

- **Tela de entrada do Foundry** (a página de login): na tela de configuração, edite o mundo e, em *Imagem de fundo*, use `modules/t20-avatares-de-arton/assets/tela-inicial.webp`.
- **Cena de abertura:** importe a cena *O Retorno dos Deuses* do compêndio **Tela Inicial** e marque-a como cena inicial.

Para gerar de novo a tela e os retratos a partir do PDF:

```
python tools/arte.py "<PDF do Deuses de Arton>"
python tools/extrair.py "<PDF do Deuses de Arton>"
```
