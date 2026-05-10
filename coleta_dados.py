import requests
import pandas as pd
import time
import urllib3

# Desativa avisos de SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def gerar_resumo_estatistico(df, nome_recurso):
    """Gera uma análise rápida dos dados extraídos"""
    print(f"\n📊 --- RESUMO ANALÍTICO: {nome_recurso.upper()} ---")
    print(f"Total de registros importados: {len(df)}")
    
    # Identificar colunas de valor (nomes comuns em APIs de transparência)
    colunas_valor = ['valor_total', 'valor_contrato', 'valor_convenio', 'valor']
    col_encontrada = next((c for c in colunas_valor if c in df.columns), None)
    
    if col_encontrada:
        # Converte para numérico e soma
        total = pd.to_numeric(df[col_encontrada], errors='coerce').sum()
        print(f"💰 Valor Total Movimentado: R$ {total:,.2f}")
    
    # Mostrar as 5 primeiras colunas para o professor ver a estrutura
    print(f"📋 Colunas Identificadas: {', '.join(df.columns[:5])}...")
    print("-" * 40)

def coletar_endpoint(nome_recurso):
    base_url = f"https://api-dados-abertos.cearatransparente.ce.gov.br/transparencia/contratos/{nome_recurso}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Referer': 'https://cearatransparente.ce.gov.br/'
    }
    
    params = {
        "data_assinatura_inicio": "01/01/2023",
        "data_assinatura_fim": "31/12/2023",
        "page": 1
    }
    
    dados_acumulados = []
    print(f"\n🚀 Iniciando coleta de {nome_recurso.upper()}...")
    
    try:
        response = requests.get(base_url, params=params, headers=headers, timeout=30, verify=False)
        
        if response.status_code == 200:
            dados = response.json()
            
            if isinstance(dados, list):
                dados_acumulados = dados
            elif isinstance(dados, dict) and 'data' in dados:
                dados_acumulados = dados['data']
            
            return pd.DataFrame(dados_acumulados)
        else:
            print(f"❌ Erro HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
            
    return pd.DataFrame()

def principal():
    recursos = ["contratos", "convenios"]
    for recurso in recursos:
        df = coletar_endpoint(recurso)
        if not df.empty:
            # Salvar CSV
            nome_arquivo = f"{recurso}_extraidos.csv"
            df.to_csv(nome_arquivo, index=False, encoding='utf-8-sig')
            
            # Gerar Resumo na tela
            gerar_resumo_estatistico(df, recurso)
            print(f"✅ Arquivo {nome_arquivo} gerado com sucesso.")
        else:
            print(f"⚠️ Nenhum dado encontrado para {recurso}.")

if __name__ == "__main__":
    principal()