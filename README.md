# Termômetro de churn

MVP acadêmico que classifica contratos de telecomunicações para ajudar a priorizar uma revisão de retenção. O Flask carrega o pipeline já treinado; não depende do Colab para predizer.

## Rodar o app

Use **Python 3.12 ou mais recente**. Execute os comandos na **pasta que contém `app.py` e `requirements-dev.txt`**, não na sua pasta de usuário. Se já tinha iniciado o Flask da versão anterior, pare-o com `Ctrl+C` antes de atualizar e reiniciar.

### Windows — Prompt de Comando (CMD)

No Explorador de Arquivos, entre na pasta do projeto, digite `cmd` na barra de endereço e pressione Enter. No Prompt aberto nessa pasta:

```bat
dir requirements-dev.txt
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m flask --app app run
```

Se `dir` disser que o arquivo não existe, entre na pasta correta antes de continuar. Os comandos usam o Python da `.venv` diretamente, então não precisam de ativação. No PowerShell, use `.\.venv\Scripts\python.exe` no lugar de `.venv\Scripts\python.exe`.

### Linux/macOS — Bash

```bash
ls requirements-dev.txt
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m flask --app app run
```

Abra <http://127.0.0.1:5000>, preencha o formulário com valores de exemplo e clique em **Classificar contrato**. `POST /predict` retorna `churn` (booleano) e `classification` (“Risco sinalizado” ou “Risco não sinalizado”). O resultado não é uma probabilidade calibrada. `GET /health` mostra se o modelo foi carregado.

Os campos de cobrança da API e do formulário são em reais. Para compatibilidade com o CSV, o backend divide os valores por 5: **R$ 325,00** vira **65** unidades da base. Essa escala fixa é apenas ilustrativa, não uma cotação nem validação para clientes brasileiros. O valor total já pago é opcional e, quando ausente, é imputado pelo pipeline.

## Notebook e dados

- No [Colab](https://colab.research.google.com/), use **Arquivo → Fazer upload do notebook**, escolha `notebooks/termometro_de_churn.ipynb` e clique em **Ambiente de execução → Executar tudo**. O upload abre uma nova cópia; para guardá-la no Drive, use **Arquivo → Salvar uma cópia no Drive**.
- O notebook usa `data/dataset.csv` num clone local; no Colab, tenta primeiro o CSV Raw de `main` e usa a revisão fixada da IBM se a URL falhar. Veja [origem e licença](data/README.md).
- Ele compara KNN, Árvore, Naive Bayes e SVM, otimiza hiperparâmetros em CV e seleciona o limiar no treino. O holdout estratificado (`seed=42`) é reservado para a avaliação final. `models/model.joblib` inclui o pré-processador e o limiar; `models/evaluation.json` registra protocolo e métricas. Ambos já acompanham o pacote. Se refizer o treino, baixe os dois da pasta `models/` do Colab e atualize essa pasta no clone.

### Resultado e uso responsável

O Naive Bayes foi selecionado pela validação cruzada. No holdout de 1.409 registros, obteve **77,93% de acurácia, 0,721 de F1 macro e 0,592 de F1 para `Churn=Yes`**. O pytest recalcula acurácia e F1 macro, com mínimos de `0,75` e `0,70`. O F1 da classe positiva é reportado separadamente.

Dos 374 cancelamentos, 148 não foram sinalizados; outros 163 clientes foram sinalizados sem cancelar. Não use a saída para decisões automáticas nem envie dados reais de clientes ao app. Os testes cobrem validação de entrada, a integração e desempenho. O servidor só carrega o artefato do projeto: um arquivo `joblib` de terceiros pode executar código ao ser carregado.

## Push manual da atualização

Extraia o ZIP. Copie os arquivos da pasta extraída para o clone do [repositório GitHub](https://github.com/JGPasinato/Term-metro-de-churn) (incluindo `.gitignore` e `models/`). **Preserve a pasta `.git`** do clone; não rode `git init` de novo. No CMD aberto no clone:

```bat
git status --short
git add -- .gitignore README.md app.py requirements.txt models notebooks static templates tests
git commit -m "Treina e integra o classificador de churn"
git push -u origin main
```

Os comandos pressupõem que você está na branch `main`; confira com `git branch --show-current`. Não inclua `.venv/`. Para a entrega acadêmica, ainda falta gravar o vídeo de até 3 minutos e colocar o link no README.
