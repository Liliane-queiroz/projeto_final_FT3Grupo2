=======================================================

# Produtividade de Soja por Município — Brasil 2024

=======================================================

## Objetivo do Projeto

Analisar e comparar a produtividade agrícola de soja em diferentes municípios brasileiros, identificando quais localidades apresentam o melhor rendimento (kg/ha) e investigando os fatores que explicam essas diferenças de produtividade.

## Pergunta Investigada

**Qual município apresenta a maior produtividade em soja (uma cultura agrícola a escolha do grupo) e o que pode explicar esse resultado?**

## Integrantes do Grupo 02

- Liliane
- Felipe
- Gustavo

## Ferramentas Utilizadas

- **Linguagem de programação:** Python 3.14
- **Bibliotecas principais:** Pandas, NumPy
- **Processamento de dados:** ETL (Extract, Transform, Load)
- **Visualização:** Power BI
- **Controle de versão:** Git/GitHub
- **IDE:** VS Code

## Fontes de Dados

## Os dados utilizados neste projeto foram obtidos de três fontes oficiais brasileiras:

**Produção agricola municipal (SIDRA/IBGE)**
https://sidra.ibge.gov.br/tabela/5457

**Agência nacional de águas(ANA):**
https://metadados.snirh.gov.br/geonetwork/srv/api/records/1b19cbb4-10fa-4be4-96db-b3dcd8975db0

**Instituito nacional de metereologia (INMET)**
https://portal.inmet.gov.br/dadoshistoricos

## Artigos usados para complemento:

**Produtividade da Soja: Como o Clima Afeta a Safra [2025]**
https://aegro.com.br/blog/chuva-temperatura-impacto-produtividade-soja/

**maps - Barra-Bhaia**
https://www.google.com/maps/place/Barra+-+BA/@-11.0821826,-43.9819887,9z/data=!3m1!4b1!4m6!3m5!1s0x7667f86c347b4f7:0x284c8e1813a8a1b7!8m2!3d-11.0897262!4d-43.1391246!16s%2Fm%2F08074s5?entry=ttu&g_ep=EgoyMDI2MDcyNi4wIKXMDSoASAFQAw%3D%3D

**Região do Médio São Francisco apresenta grande potencial para soja em áreas irrigadas**
https://falabarreiras.com/agronegocio/regiao-do-medio-sao-francisco-apresenta-grande-potencial-para-soja-em-areas-irrigadas/

**Plantio da soja avança no Brasil e oeste da Bahia se destaca**
https://pensaragro.com.br/plantio-da-soja-avanca-no-brasil-e-oeste-da-bahia-se-destaca/

**Bahia encerra safra de soja 2024/2025 com maior produtividade dos últimos 30 anos e consolidação de práticas sustentáveis**
https://aiba.org.br/bahia-encerra-safra-de-soja-2024-2025-com-maior-produtividade-dos-ultimos-30-anos-e-consolidacao-de-praticas-sustentaveis/

maps- Barra-Bhaia
https://www.google.com/maps/place/Barra+-+BA/@-11.0821826,-43.9819887,9z/data=!3m1!4b1!4m6!3m5!1s0x7667f86c347b4f7:0x284c8e1813a8a1b7!8m2!3d-11.0897262!4d-43.1391246!16s%2Fm%2F08074s5?entry=ttu&g_ep=EgoyMDI2MDcyNi4wIKXMDSoASAFQAw%3D%3D

irrigação localizada
https://cenva.com.br/blog/agricultura-e-irrigacao/sistema-de-irrigacao-localizada/


**irrigação localizada**
https://cenva.com.br/blog/agricultura-e-irrigacao/sistema-de-irrigacao-localizada/

## estrutura das pastas:

projeto_final_FT3Grupo2/
├── bases_originais/
│ ├── producao_agricola_soja.csv
│ ├── INMET_clima_municipio_barra.csv
│ └── ANA_irrigacao.xlsx
├── bases_tratadas/
│ ├── soja_tratada.csv
│ ├── clima_barra_mensal.csv
│ ├── irrigacao_tratada.csv
│ └── base_integrada_final.csv
├── etl/
│ └── etl_projeto.py
├── dashboard/
│ └── Dashboard.pbix e o link
├── documentacao/
│ └── Documentacao_produtividade_de_soja_FT3Grupo2.docx
├── README.md

## Como Executar o Projeto

### Pré-requisitos

- Python 3.8+
- Pandas
- NumPy
- Power BI Desktop (para visualizar o dashboard)

### Instalação de Dependências

```bash
pip install pandas numpy openpyxl
```

### Executar o ETL

1. Navegue até a pasta do projeto:

```bash
cd projeto_final_FT3Grupo2
```

2. Execute o script ETL:

```bash
python etl/etl_projeto.py
```

O script irá:

- Ler os arquivos originais em `bases_originais/`
- Limpar e transformar os dados
- Gerar os arquivos tratados em `bases_tratadas/`
- Exibir um resumo no terminal com os resultados principais

### Visualizar o Dashboard

1. Abra o Power BI Desktop
2. Abra o arquivo `dashboard/Dashboard.pbix`
   ou:

3. Os dados já estarão carregados a partir dos arquivos tratados

## Principais Descobertas

- **Município líder:** Barra (BA) com rendimento de **4.943 kg/ha**
- **Área plantada:** 106 hectares
- **Chuva anual em Barra:** 351 mm (abaixo do necessário: 450–800 mm)
- **Área irrigada em Barra:** 1.297 hectares (20× acima da mediana nacional)
- **Conclusão:** A liderança em produtividade se deve à **irrigação eficiente**, não ao clima favorável

## Limitações

1. A base de irrigação (ANA) abrange **todas as culturas** do município, não apenas soja
2. A área plantada de Barra é **muito pequena** (106 ha), representando um caso específico
3. Dados de clima disponíveis apenas para **Barra** (um município)
4. Dados de irrigação referem-se a **2021**, não aos dados mais recentes
