# Comece aqui

Primeira vez por aqui? Calma, você não precisa entender o projeto inteiro para ver ele funcionando. São três níveis. Cada um funciona sozinho, e você para no que quiser. Os outros documentos do projeto estão em inglês.

| Nível | Tempo | Precisa de | O que você vê |
|---|---|---|---|
| 1. Derrubar a energia | 10 min | Só Python | Uma tela com botões de falha e três máquinas reagindo ao vivo |
| 2. Rodar os roteiros | 5 min | Python e uma biblioteca | 22 roteiros de comissionamento, com gráficos e relatório |
| 3. Levar para o CODESYS | 30 min ou mais | CODESYS no Windows | O mesmo código compilado em uma ferramenta de CLP |

**Uma palavra antes.** CRAH é a máquina que sopra ar frio em um data center. Comissionar é provar, antes de entregar, que tudo funciona, inclusive quando a energia cai. O corredor frio é o lado por onde o ar frio entra nos servidores.

## Nível 1. Derrubar a energia

1. Instale o Python 3.10 ou mais novo em [python.org](https://www.python.org/downloads/). No Windows, marque a opção "Add python.exe to PATH" na instalação.
2. Baixe o projeto. Quem usa Git faz `git clone https://github.com/MandyFreire/crah-commissioning-bench.git`. Quem não usa clica em **Code** e depois em **Download ZIP** aqui no GitHub, e descompacta.
3. Abra um terminal dentro da pasta do projeto e rode:

   ```
   python sim/hmi.py
   ```

4. Abra http://localhost:8080 no navegador.

Agora clique em **Utility lost**, no quadro **Site**. As três máquinas param, o gerador assume e elas voltam em sequência. Acompanhe a temperatura do corredor frio no gráfico: as linhas tracejadas marcam 27 °C e 32 °C. Clique de novo no botão para a energia voltar.

Outras coisas para tentar:

| Botão | O que observar |
|---|---|
| **Fan seized** na CRAH-1 | As outras duas máquinas compensam? |
| **Valve stuck** em uma máquina | Este caso revelou um defeito real no código, já corrigido |
| **Generator inhibited** e depois **Utility lost** | A sala esquentando sem socorro |

O botão **Reset trips** rearma as máquinas que desarmaram. Para desligar a tela, aperte `Ctrl+C` no terminal.

## Nível 2. Rodar os roteiros

```
python -m pip install matplotlib
python tests/run_all.py meu-teste
```

Em cerca de 10 segundos aparece `21 of 22 passed`. **O que falha é esperado:** o L5-04 mostra que, com um gerador que demora 45 s para partir, o corredor chega a 32,8 °C e passa do limite de 32 °C. É uma decisão de projeto em aberto, e não um erro da sua instalação.

O relatório e os gráficos ficam em `results/meu-teste/`. Comece pelo `L5-01.png`, a queda de energia.

## Nível 3. Levar para o CODESYS

Abra um projeto no CODESYS e execute o script [`codesys/import_st.py`](codesys/import_st.py) por **Tools > Scripting > Execute Script File**. Os detalhes estão em [Run it](README.md#run-it), no README, e o que já foi conferido está no [registro do CODESYS](results/codesys-run-01.md).

## Deu ruim?

| Sintoma | O que fazer |
|---|---|
| `python` não é reconhecido | No Windows, use `py` no lugar de `python`, ou reinstale marcando "Add python.exe to PATH". No Mac e no Linux, use `python3` |
| "No module named 'matplotlib'" | Rode `python -m pip install matplotlib`. Só o nível 2 precisa dele |
| A página não abre | Confira se o terminal do `hmi.py` continua aberto e se nada mais usa a porta 8080 |
| No Linux, o `pip` recusa a instalação | Crie um ambiente com `python3 -m venv .venv`, ative com `source .venv/bin/activate` e repita |

## Por onde seguir

- [README.md](README.md), com os resultados e os limites
- [Sequência de operação](docs/01-sequence-of-operation.md), o que cada máquina deve fazer e quando
- [Registro de pendências](docs/03-issue-log.md), com os defeitos encontrados
- [`scripts/`](scripts), os roteiros em branco para preencher em campo
