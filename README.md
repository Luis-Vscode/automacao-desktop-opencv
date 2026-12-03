# Automação de Desktop com Python e OpenCV

Scripts da aula prática de automação de desktop usando Python, `pynput`, `mss` e `opencv-python`. O projeto vai evoluindo cenário por cenário até montar um robô completo que encontra o Bloco de Notas na tela, clica nele, digita um relatório, salva uma captura de tela e pode ser interrompido a qualquer momento com `Esc`.

## Como executar

1. Crie e ative o ambiente virtual:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Teste o ambiente:
   ```bash
   python teste.py
   ```

4. Execute os scripts na ordem (`01` até `10`). Antes de rodar os scripts de reconhecimento por imagem (`05`, `06`, `07` e `10`), execute `04_referencia.py` para gerar `referencia.png`.

## Estrutura dos arquivos

- `visao.py`: funções de captura de tela, cálculo de centro, indicação com `F8`, template matching, espera com timeout, multiescala e detecção por cor HSV.
- `teste.py`: verifica a captura do monitor e o fator de escala.
- `01_posicao_fixa.py`: demonstra a falha ao usar coordenadas fixas quando a janela muda de lugar.
- `02_indicacao.py`: captura a posição do alvo sob demanda com a tecla `F8`.
- `03_teclado.py`: demonstra a importância de clicar na janela antes de digitar.
- `04_referencia.py`: recorta a imagem de referência (`referencia.png`) da tela.
- `05_localizar.py`: encontra o alvo com template matching e testa diferentes limiares.
- `06_esperar.py`: repete a busca até o alvo aparecer ou atingir o tempo limite.
- `07_multiescala.py`: testa o reconhecimento quando o alvo muda de tamanho.
- `08_alvo_verde.py` e `09_localizar_cor.py`: localizam um botão dinâmico pela cor em HSV.
- `10_projeto.py`: robô final com fallback em cadeia (escala única -> multiescala -> indicação com `F8`) e tecla de emergência `Esc`.

## Perguntas de verificação

1. **Por que uma coordenada fixa falha em outro computador?**  
   Porque a coordenada pertence à tela, e não ao elemento. Se a janela mudar de posição, ou se a resolução/escala do monitor for diferente, o clique erra o alvo.

2. **Qual limitação da indicação o OpenCV resolve, e qual limitação ele traz?**  
   Resolve a necessidade de um humano indicar o alvo a cada execução. Por outro lado, depende de o alvo estar visível na tela e visualmente parecido com a imagem de referência.

3. **O que significa uma similaridade de 0,95? E de 0,40?**  
   `0,95` indica uma correspondência muito alta (quase certamente é o alvo). Já `0,40` indica baixa semelhança (provavelmente é outra região da tela).

4. **Por que clicamos no centro do alvo e não no canto?**  
   O OpenCV retorna o canto superior esquerdo do recorte encontrado. Clicar no centro garante que o clique caia dentro do elemento e não na borda ou fora dele.

5. **O texto do robô apareceu dentro do editor de código. O que aconteceu e como evitar?**  
   O teclado sempre envia o texto para a janela em foco, que ainda era o editor de código. Para evitar isso, é preciso clicar na janela de destino e aguardar uma pequena pausa antes de digitar.
