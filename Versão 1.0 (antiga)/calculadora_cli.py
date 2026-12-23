# VERSÃO 1.0 (ORIGINAL) — Calculadora de desgaste de dente de engrenagem de transportador metálico.
# Mantida apenas como referência histórica. A versão atual é o app web (pasta app).

import numpy as np
import matplotlib.pyplot as plt

def calcular_manutencao_corrigida():
    # --- ENTRADAS INICIAIS ---
    print("--- CONFIGURAÇÃO DO ATIVO ---")
    try:
        esp_nominal = float(input("Espessura nominal do dente (mm): "))
        esp_minima = float(input("Espessura mínima permitida (mm): "))
    except ValueError:
        print("Erro: Insira apenas números.")
        return
        
    limite_total = esp_nominal - esp_minima
    
    print("\n--- HISTÓRICO DE MEDIÇÕES ---")
    horas = []
    desgaste = []
    
    while True:
        entrada = input("Hora e Desgaste acumulado em mm (ou 'fim'): ")
        if entrada.lower() == 'fim':
            break
        try:
            h, d = map(float, entrada.split(','))
            horas.append(h)
            desgaste.append(d)
        except ValueError:
            print("Formato inválido. Use o padrão: 100, 5")

    if len(horas) < 2:
        print("Erro: São necessários pelo menos 2 pontos de medição.")
        return

    # --- CÁLCULO DA TENDÊNCIA (POLINOMIAL GRAU 2) ---
    modelo = np.polyfit(horas, desgaste, 2)
    funcao = np.poly1d(modelo)

    # Cálculo da raiz (hora da falha)
    coef_ajustados = modelo.copy()
    coef_ajustados[-1] -= limite_total
    raizes = np.roots(coef_ajustados)
    raizes_reais = raizes[np.isreal(raizes)].real
    
    # Pega a primeira raiz lógica após a última medição
    futuras = [r for r in raizes_reais if r > max(horas)]
    hora_falha_original = min(futuras) if futuras else (limite_total / (max(desgaste)/max(horas)))

    # --- EXIBIÇÃO DOS RESULTADOS ---
    print(f"\n--- DIAGNÓSTICO ATUAL ---")
    print(f"Limite crítico: {limite_total:.2f} mm de desgaste.")
    print(f"Previsão de atingir o limite em: {hora_falha_original:.2f} horas.")
    print(f"Equivale a: {hora_falha_original/24:.2f} dias.")

    # --- INTERVENÇÃO ---
    print("\n" + "="*30)
    pergunta = input("Houve alguma intervenção/solda recentemente? (s/n): ").lower()
    
    if pergunta == 's':
        desgaste_pos_solda = float(input("Qual o desgaste atual após a solda? (0 para nominal): "))
        
        # Taxa média de desgaste (Desgaste Máx / Tempo Máx)
        taxa_media = max(desgaste) / max(horas)
        folga_restante = limite_total - desgaste_pos_solda
        tempo_restante = folga_restante / taxa_media
        
        print(f"\n--- NOVA PROJEÇÃO PÓS-SOLDA ---")
        print(f"Margem restante: {folga_restante:.2f} mm.")
        print(f"Próxima intervenção em mais: {tempo_restante:.2f} horas de operação.")
        print(f"Tempo estimado: {tempo_restante/24:.2f} dias ou {tempo_restante/168:.2f} semanas.")
    
    # --- GERAR GRÁFICO ---
    x_plot = np.linspace(0, hora_falha_original * 1.1, 100)
    y_plot = funcao(x_plot)

    plt.figure(figsize=(10, 6))
    plt.plot(x_plot, y_plot, label='Curva de Desgaste', color='blue', linestyle='--')
    plt.axhline(y=limite_total, color='red', label='Limite Máximo Permitido')
    plt.scatter(horas, desgaste, color='black', label='Medições')
    
    plt.title("Projeção de Vida Útil da Engrenagem")
    plt.xlabel("Horas de Operação")
    plt.ylabel("Desgaste (mm)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()

if __name__ == "__main__":
    calcular_manutencao_corrigida()
