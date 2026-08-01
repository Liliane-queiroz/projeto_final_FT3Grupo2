# -*- coding: utf-8 -*-
"""
etl_projeto.py - 
====================================================================
ETL COMPLETO - Projeto Final FT3 Grupo 2
Lê, trata e INTEGRA as três bases: SOJA + CLIMA + IRRIGAÇÃO
====================================================================
COMO RODAR (a partir da RAIZ do projeto):
    python etl/etl_projeto.py

PRÉ-REQUISITOS:
    pip install pandas e openpyxl
====================================================================
"""

import pandas as pd
import unicodedata
from pathlib import Path

# Diretórios
BASE_DIR = Path(".")
ORIG = BASE_DIR / "bases_originais"
TRAT = BASE_DIR / "bases_tratadas"
TRAT.mkdir(exist_ok=True)

print("\n" + "=" * 70)
print("  ETL - Produtividade de soja por município")
print("=" * 70 + "\n")


# Função para converter números com " , " para " . "
def numero_br(valor):
    """Converte '1.234,56' -> 1234.56"""
    if pd.isna(valor) or str(valor).strip() in ["..", "...", "-", "X", ""]:
        return None
    
    txt = str(valor).strip()
    txt = txt.replace(".", "")
    txt = txt.replace(",", ".")

    try:
        return float(txt)
    except:
        return None


# Função para criar chave de junção
def chave_municipio(nome, uf):
    """'Barra' + 'BA' -> 'barra|ba'"""
    if pd.isna(nome) or pd.isna(uf):
        return None
    nome = str(nome).strip().lower()
    nome = "".join(c for c in unicodedata.normalize("NFKD", nome)
                   if not unicodedata.combining(c))
    return f"{nome}|{str(uf).strip().lower()}"


# ====================================================================
# 1) SOJA (IBGE/SIDRA)
# ====================================================================
print("[1/3] Lendo e tratando SOJA (IBGE)...")

arq_soja = list(ORIG.glob("*producao*soja*.csv"))
if not arq_soja:
    print("  ERRO: arquivo de soja não encontrado em bases_originais/")
    exit(1)

soja = pd.read_csv(
    arq_soja[0], sep=";", skiprows=5, header=None,
    encoding="utf-8", dtype=str,
)
soja.columns = [
    "nivel", "municipio_uf", "area_plantada_ha", "area_plantada_pct",
    "area_colhida_ha", "area_colhida_pct", "qtd_produzida_ton",
    "rendimento_kg_ha", "valor_producao_mil_reais", "valor_pct",
]

# Filtra só municípios
soja = soja[soja["nivel"] == "MU"].copy()

# Separa município e UF
partes = soja["municipio_uf"].str.extract(r"^(?P<municipio>.*)\s+\((?P<uf>[A-Z]{2})\)$")
soja["municipio"] = partes["municipio"].str.strip()
soja["uf"] = partes["uf"]

# Converte números
for col in ["area_plantada_ha", "area_colhida_ha", "qtd_produzida_ton",
            "rendimento_kg_ha", "valor_producao_mil_reais"]:
    soja[col] = soja[col].apply(numero_br)

# Descarta sem rendimento
soja = soja.dropna(subset=["rendimento_kg_ha"]).copy()

# Cria chave
soja["chave"] = soja.apply(lambda r: chave_municipio(r["municipio"], r["uf"]), axis=1)

# Ranking
soja["rank_produtividade"] = soja["rendimento_kg_ha"].rank(ascending=False, method="min").astype(int)

# Salva tratada
cols_soja = ["municipio", "uf", "rendimento_kg_ha", "rank_produtividade",
             "area_plantada_ha", "area_colhida_ha", "qtd_produzida_ton",
             "valor_producao_mil_reais", "chave"]
soja[cols_soja].to_csv(TRAT / "soja_tratada.csv", index=False, encoding="utf-8-sig", sep=";", decimal=",")

print(f"  ✓ {len(soja)} municípios com dados de soja")
lider = soja.loc[soja["rendimento_kg_ha"].idxmax()]
print(f"    Líder: {lider['municipio']} ({lider['uf']}) = {lider['rendimento_kg_ha']:.0f} kg/ha em {lider['area_plantada_ha']:.0f} ha\n")


# ====================================================================
# 2) CLIMA (INMET - Barra/BA)
# ====================================================================
print("[2/3] Lendo e tratando CLIMA (INMET)...")

arq_inmet = list(ORIG.glob("*INMET*.CSV")) + list(ORIG.glob("*INMET*.csv"))
if not arq_inmet:
    print("  ERRO: arquivo INMET não encontrado em bases_originais/")
    exit(1)

inmet = pd.read_csv(
    arq_inmet[0], sep=";", skiprows=8, encoding="utf-8", decimal=",",
)

inmet.rename(columns={
    inmet.columns[2]: "chuva_mm",  
    inmet.columns[7]: "temp_c",    
}, inplace=True)    

inmet = inmet.drop(columns=["Unnamed: 19"])

# Renomeia colunas de interesse
col_mapping = {
    "PRECIPITAÇÃO TOTAL, HORÁRIO (mm)": "chuva_mm",
    "TEMPERATURA DO AR - BULBO SECO, HORARIA (°C)": "temp_c",
}
inmet = inmet.rename(columns=col_mapping)

# Data e mês
inmet["Data"] = pd.to_datetime(inmet["Data"], format="%Y/%m/%d")
inmet["mes"] = inmet["Data"].dt.month

# Indicadores anuais
chuva_ano = inmet["chuva_mm"].sum()
temp_media = inmet["temp_c"].mean()
temp_max = inmet["temp_c"].max()

# Período crítico da soja (nov a mar)
mes_critico = inmet["mes"].isin([11, 12, 1, 2, 3])
chuva_critico = inmet.loc[mes_critico, "chuva_mm"].sum()

# Resumo mensal
clima_mensal = inmet.groupby("mes").agg(
    chuva_mm=("chuva_mm", "sum"),
    temp_media_c=("temp_c", "mean"),
).reset_index()

nomes_meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
               "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
clima_mensal["mes_nome"] = clima_mensal["mes"].apply(lambda m: nomes_meses[m - 1])
clima_mensal["municipio"] = "Barra"
clima_mensal["uf"] = "BA"
clima_mensal.to_csv(TRAT / "clima_barra_mensal.csv", index=False, encoding="utf-8-sig", sep=";", decimal=",")

# Barra anual para integrar
clima_barra = pd.DataFrame([{
    "chave": chave_municipio("Barra", "BA"),
    "chuva_ano_mm": round(chuva_ano, 1),
    "chuva_nov_mar_mm": round(chuva_critico, 1),
    "temp_media_c": round(temp_media, 1),
    "temp_max_c": round(temp_max, 1),
}])

print(f"  ✓ {len(inmet)} leituras horárias de Barra")
print(f"    Chuva total 2024: {chuva_ano:.0f} mm")
print(f"    Chuva período crítico (nov-mar): {chuva_critico:.0f} mm")
print(f"    (referência: soja precisa de 450-800 mm por ciclo)\n")


# ====================================================================
# 3) IRRIGAÇÃO (AGÊNCIA NACIONAL DE ÁGUAS (ANA) Atlas 2021)
# ====================================================================
print("[3/3] Lendo e tratando IRRIGAÇÃO (ANA)...")

arq_ana = list(ORIG.glob("*ANA*.xlsx"))
if not arq_ana:
    print("  ERRO: arquivo ANA não encontrado em bases_originais/")
    exit(1)

# Abre a aba Atlas_mun com cabeçalho na linha 6
ana = pd.read_excel(arq_ana[0], sheet_name="Atlas_mun", header=6)

# Renomeia as colunas que importam
col_mapping_ana = {
    "Município": "municipio",
    "UF": "uf",
    "Área Total Irrigada": "area_irrigada_ha",
    "Grupo Predominante no Município": "grupo_irrigacao",
    "Sistema Predominante no Município": "sistema_irrigacao",
}
ana = ana.rename(columns=col_mapping_ana)

# Tira linhas vazias
ana = ana.dropna(subset=["municipio"]).copy()

# Converte área para número
ana["area_irrigada_ha"] = pd.to_numeric(ana["area_irrigada_ha"], errors="coerce").round(1)

# Cria chave
ana["chave"] = ana.apply(lambda r: chave_municipio(r["municipio"], r["uf"]), axis=1)

# Salva tratada
cols_ana = ["chave", "area_irrigada_ha", "grupo_irrigacao", "sistema_irrigacao"]
ana[cols_ana].to_csv(TRAT / "irrigacao_tratada.csv", index=False, encoding="utf-8-sig", sep=";", decimal=",")

mediana_irrig = ana["area_irrigada_ha"].median()
print(f"  ✓ {len(ana)} municípios com dados de irrigação")
print(f"    Mediana nacional: {mediana_irrig:.0f} ha\n")


# ====================================================================
# 4) INTEGRAÇÃO DAS TRÊS BASES
# ====================================================================
print("[INTEGRAÇÃO] Juntando as três bases pela chave 'município'...")

# Começa com soja (base principal) e junta as outras
final = soja[cols_soja].merge(ana[cols_ana], on="chave", how="left")
final = final.merge(clima_barra, on="chave", how="left")

# Flag: irrigação acima da mediana?
final["irrigacao_acima_mediana"] = final["area_irrigada_ha"] > mediana_irrig

# Ordena por produtividade
final = final.sort_values("rendimento_kg_ha", ascending=False)

# Remove a chave (evitar poluição visual no power bi)
final = final.drop(columns=["chave"])

# Salva final
final.to_csv(TRAT / "base_integrada_final.csv", index=False, encoding="utf-8-sig",sep=";", decimal=",")

n_pareados = final["area_irrigada_ha"].notna().sum()
pct_pareados = 100 * n_pareados / len(final)
print(f"  ✓ Base integrada: {len(final)} municípios")
print(f"    {n_pareados} com irrigação pareada ({pct_pareados:.0f}%)\n")


# ====================================================================
# RESUMO FINAL
# ====================================================================
print("=" * 70)
print("  TOP 5 EM PRODUTIVIDADE")
print("=" * 70)

for _, r in final.head(5).iterrows():
    linha = (f"  {r['rank_produtividade']:>2}º  {r['municipio']:<22} {r['uf']}  "
             f"{r['rendimento_kg_ha']:>6.0f} kg/ha")
    if pd.notna(r.get("area_irrigada_ha")):
        linha += f"  | {r['area_irrigada_ha']:>7.0f} ha irrig"
    if pd.notna(r.get("chuva_ano_mm")):
        linha += f"  | {r['chuva_ano_mm']:>6.0f} mm chuva"
    print(linha)

print("\n" + "=" * 70)
print("  ✓ ETL CONCLUÍDO COM SUCESSO")
print("=" * 70)
print("\nArquivos gerados em bases_tratadas/:")
print("  • soja_tratada.csv")
print("  • clima_barra_mensal.csv")
print("  • irrigacao_tratada.csv")
print("  • base_integrada_final.csv")
print()