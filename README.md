# Termômetro de churn

MVP acadêmico para estimar a chance de cancelamento de planos de telecomunicações. Esta versão é o **scaffold**: contém dados, notebook inicial, interface, rota Flask e testes de contrato. Ainda não treina nem serve um modelo.

## Rodar o scaffold

Use Python 3.11 ou 3.12. Na pasta deste README:

```shell
python -m venv .venv
```

Ative com `.venv\Scripts\Activate.ps1` no PowerShell ou `source .venv/bin/activate` em Bash. Depois:

```shell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m flask --app app run
```

Abra <http://127.0.0.1:5000>. O formulário faz uma chamada real a `POST /predict`, que responde `503` enquanto não houver modelo treinado. Não há classificação fictícia. `GET /health` verifica apenas se a API está no ar.

## Notebook e dados

- Abra `notebooks/termometro_de_churn.ipynb` no [Colab](https://colab.research.google.com/) por **Arquivo → Fazer upload do notebook**. Para continuar usando o link do Drive já criado, substitua a célula vazia pelo conteúdo do notebook inicial. O scaffold não altera o arquivo no Drive.
- O notebook usa `data/dataset.csv` se estiver num clone local, tenta o CSV Raw de `main` no Colab e, antes do primeiro push, usa a versão fixada da fonte IBM. Veja [origem e licença](data/README.md).

## Próximos passos da entrega

1. No notebook, separar um conjunto de teste estratificado antes de treinar. Montar pipelines de pré-processamento e comparar KNN, Árvore de Decisão, Naive Bayes e SVM usando só o treino para seleção.
2. Exportar o pipeline vencedor com pré-processamento e modelo juntos. Definir o esquema de entrada a partir das features selecionadas e alinhar o formulário e a API com ele.
3. Medir accuracy e F1 no teste separado (metas: `0,75` e `0,70`). Documentar qual F1 foi usado, com destaque para a classe `Churn=Yes`. Adicionar o teste de desempenho após exportar o modelo; os testes atuais não validam a qualidade do modelo.
4. Completar a reflexão de segurança e gravar o vídeo de até 3 min. Não enviar dados reais de clientes ao app. Quando integrar o modelo, carregar apenas o artefato gerado pelo próprio projeto: formatos como `joblib` não são seguros para arquivos de origem desconhecida.

## Primeiro push manual

Extraia o ZIP. Na pasta `termometro-de-churn` extraída, execute os comandos abaixo. Eles pressupõem que o repositório remoto [JGPasinato/Term-metro-de-churn](https://github.com/JGPasinato/Term-metro-de-churn) continua vazio. Se já tiver commits, clone-o e copie os arquivos para o clone antes de commitar.

```shell
git init -b main
git add .
git commit -m "Adiciona scaffold do Termômetro de churn"
git remote add origin https://github.com/JGPasinato/Term-metro-de-churn.git
git push -u origin main
```
